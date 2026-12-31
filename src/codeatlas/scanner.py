"""Static Python source scanner. Parsed source is never imported or executed."""
from __future__ import annotations

import ast
import fnmatch
import tokenize
from collections import defaultdict
from collections.abc import Iterator
from pathlib import Path

from codeatlas.models import Edge, Graph, Issue, Node

DEFAULT_IGNORES = (
    ".git", ".hg", ".svn", ".venv", "venv", "env", "__pycache__",
    ".mypy_cache", ".pytest_cache", ".ruff_cache", "node_modules",
    "build", "dist", "site-packages", ".tox",
)


def _module_name(relative: Path) -> str:
    parts = list(relative.with_suffix("").parts)
    if parts and parts[-1] == "__init__":
        parts.pop()
    return ".".join(parts)


def _is_excluded(relative: str, patterns: tuple[str, ...]) -> bool:
    return any(fnmatch.fnmatch(relative, pattern) for pattern in patterns)


class SymbolVisitor(ast.NodeVisitor):
    """Collect module-level declarations and declarations inside classes."""

    def __init__(self, path: str, module_id: str) -> None:
        self.path = path
        self.module_id = module_id
        self.nodes: list[Node] = []
        self.edges: list[Edge] = []
        self.scope: list[str] = []

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        qualified = ".".join([*self.scope, node.name])
        symbol_id = f"{self.path}::{qualified}"
        self.nodes.append(Node(symbol_id, "class", node.name, self.path, node.lineno, qualified))
        parent_id = f"{self.path}::" + ".".join(self.scope) if self.scope else self.module_id
        self.edges.append(Edge(parent_id, symbol_id, "contains"))
        self.scope.append(node.name)
        for child in node.body:
            self.visit(child)
        self.scope.pop()

    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        qualified = ".".join([*self.scope, node.name])
        symbol_id = f"{self.path}::{qualified}"
        self.nodes.append(Node(symbol_id, "function", node.name, self.path, node.lineno, qualified))
        parent_id = f"{self.path}::" + ".".join(self.scope) if self.scope else self.module_id
        self.edges.append(Edge(parent_id, symbol_id, "contains"))
        self.scope.append(node.name)
        for child in node.body:
            self.visit(child)
        self.scope.pop()

    visit_FunctionDef = _visit_function
    visit_AsyncFunctionDef = _visit_function


class ComplexityVisitor(ast.NodeVisitor):
    """A lightweight cyclomatic-complexity estimate for each module."""

    BRANCH_NODES = (
        ast.If, ast.For, ast.AsyncFor, ast.While, ast.IfExp,
        ast.ExceptHandler, ast.With, ast.AsyncWith, ast.Match,
    )

    def __init__(self) -> None:
        self.complexity = 1

    def generic_visit(self, node: ast.AST) -> None:
        if isinstance(node, self.BRANCH_NODES):
            self.complexity += 1
        elif isinstance(node, ast.BoolOp):
            self.complexity += max(0, len(node.values) - 1)
        super().generic_visit(node)


class FunctionComplexityVisitor(ComplexityVisitor):
    """Measure one function without counting nested definitions."""

    def visit_FunctionDef(self, node: ast.FunctionDef) -> None:
        return

    def visit_AsyncFunctionDef(self, node: ast.AsyncFunctionDef) -> None:
        return

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        return


class FunctionMetricVisitor(ast.NodeVisitor):
    """Collect deterministic complexity metrics for declared functions."""

    def __init__(self, path: str) -> None:
        self.path = path
        self.scope: list[str] = []
        self.metrics: list[dict[str, int | str]] = []

    def _visit_function(self, node: ast.FunctionDef | ast.AsyncFunctionDef) -> None:
        visitor = FunctionComplexityVisitor()
        for statement in node.body:
            visitor.visit(statement)
        self.metrics.append({
            "name": ".".join([*self.scope, node.name]),
            "path": self.path,
            "line": node.lineno,
            "end_line": getattr(node, "end_lineno", node.lineno) or node.lineno,
            "complexity": visitor.complexity,
        })
        self.scope.append(node.name)
        for statement in node.body:
            self.visit(statement)
        self.scope.pop()

    visit_FunctionDef = _visit_function
    visit_AsyncFunctionDef = _visit_function

    def visit_ClassDef(self, node: ast.ClassDef) -> None:
        self.scope.append(node.name)
        for statement in node.body:
            self.visit(statement)
        self.scope.pop()


def _resolve_imports(
    tree: ast.Module, current: str, known: set[str], is_package: bool = False
) -> set[str]:
    """Resolve local absolute/relative imports conservatively.

    A from-import is linked to a known submodule when possible, otherwise to
    its nearest known package/module (covering common re-export patterns).
    """
    resolved: set[str] = set()
    package_parts = current.split(".") if is_package else current.split(".")[:-1]

    def closest_known(name: str) -> str | None:
        parts = [part for part in name.split(".") if part]
        for end in range(len(parts), 0, -1):
            candidate = ".".join(parts[:end])
            if candidate in known and candidate != current:
                return candidate
        return None

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                target = closest_known(alias.name)
                if target:
                    resolved.add(target)
            continue
        if not isinstance(node, ast.ImportFrom):
            continue

        base_parts = package_parts.copy()
        if node.level:
            ascend = node.level - 1
            if ascend >= len(base_parts):
                continue
            if ascend:
                base_parts = base_parts[:-ascend]
            if node.module:
                base_parts.extend(node.module.split("."))
        elif node.module:
            base_parts = node.module.split(".")
        else:
            base_parts = []

        base = ".".join(base_parts)
        if base:
            target = closest_known(base)
            if target:
                resolved.add(target)
        for alias in node.names:
            if alias.name == "*":
                continue
            candidate = ".".join(part for part in (base, alias.name) if part)
            target = closest_known(candidate)
            if target:
                resolved.add(target)
            elif base:
                target = closest_known(base)
                if target:
                    resolved.add(target)
    return resolved


def _find_cycles(adjacency: dict[str, set[str]]) -> list[list[str]]:
    """Find strongly connected components without recursive DFS."""
    nodes = set(adjacency)
    for targets in adjacency.values():
        nodes.update(targets)

    visited: set[str] = set()
    finish_order: list[str] = []
    for root in sorted(nodes):
        if root in visited:
            continue
        visited.add(root)
        stack: list[tuple[str, Iterator[str]]] = [
            (root, iter(sorted(adjacency.get(root, set()))))
        ]
        while stack:
            node, neighbors = stack[-1]
            try:
                neighbor = next(neighbors)
            except StopIteration:
                finish_order.append(node)
                stack.pop()
                continue
            if neighbor not in visited:
                visited.add(neighbor)
                stack.append((neighbor, iter(sorted(adjacency.get(neighbor, set())))))

    reverse: dict[str, set[str]] = defaultdict(set)
    for source, targets in adjacency.items():
        for target in targets:
            reverse[target].add(source)

    visited.clear()
    cycles: list[list[str]] = []
    for root in reversed(finish_order):
        if root in visited:
            continue
        component: list[str] = []
        stack = [root]
        visited.add(root)
        while stack:
            node = stack.pop()
            component.append(node)
            for neighbor in sorted(reverse.get(node, set()), reverse=True):
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append(neighbor)
        if len(component) > 1:
            cycles.append(sorted(component))
    return sorted(cycles)


def scan_repository(
    root: str | Path,
    exclude: tuple[str, ...] = (),
    max_file_size: int = 1_000_000,
) -> Graph:
    """Scan Python files and return a graph with architecture metrics."""
    base = Path(root).expanduser().resolve()
    if not base.exists() or not base.is_dir():
        raise ValueError(f"Not a directory: {base}")
    if max_file_size < 1:
        raise ValueError("max_file_size must be greater than zero")

    graph = Graph(root=str(base))
    source_files: list[Path] = []
    patterns = tuple(exclude)
    for path in sorted(base.rglob("*.py")):
        relative = path.relative_to(base)
        rel = relative.as_posix()
        if any(part.startswith(".") or part in DEFAULT_IGNORES for part in relative.parts):
            continue
        if _is_excluded(rel, patterns):
            continue
        try:
            if path.is_symlink():
                continue
            if path.stat().st_size > max_file_size:
                graph.issues.append(Issue(
                    rel, f"Skipped file larger than the {max_file_size}-byte limit."
                ))
                continue
        except OSError as exc:
            graph.issues.append(Issue(rel, f"Could not inspect file: {exc}"))
            continue
        source_files.append(path)

    # Represent source-bearing directories as directories and Python packages.
    directories: set[Path] = set()
    for path in source_files:
        parent = path.parent
        while parent != base:
            directories.add(parent)
            parent = parent.parent

    directory_ids: dict[Path, str] = {}
    package_ids: dict[Path, str] = {}
    for directory in sorted(directories, key=lambda item: (len(item.parts), item.as_posix())):
        rel = directory.relative_to(base).as_posix()
        directory_id = f"directory:{rel}"
        directory_ids[directory] = directory_id
        graph.nodes.append(Node(directory_id, "directory", directory.name, rel))
        parent_id = directory_ids.get(directory.parent)
        if parent_id:
            graph.edges.append(Edge(parent_id, directory_id, "contains"))
        package_name = ".".join(directory.relative_to(base).parts)
        package_id = f"package:{package_name}"
        package_ids[directory] = package_id
        graph.nodes.append(
            Node(package_id, "package", directory.name, rel, qualified_name=package_name)
        )
        graph.edges.append(Edge(directory_id, package_id, "contains"))

    module_names: dict[str, list[str]] = defaultdict(list)
    for path in source_files:
        relative = path.relative_to(base)
        module = _module_name(relative)
        if not module and path.name == "__init__.py":
            module = base.name
        module_names[module].append(relative.as_posix())

    module_paths: dict[str, str] = {}
    module_rel_paths: dict[str, str] = {}
    module_ids_by_path: dict[str, str] = {}
    module_names_by_path: dict[str, str] = {}
    parsed: list[tuple[Path, str, ast.Module, int, int]] = []
    function_metrics: list[dict[str, int | str]] = []
    for path in source_files:
        relative = path.relative_to(base)
        rel = relative.as_posix()
        module = _module_name(relative)
        if not module and path.name == "__init__.py":
            module = base.name
        module_label = module or path.stem
        module_id = f"module:{module_label}"
        if len(module_names[module]) > 1:
            module_id = f"{module_id}@{rel}"
            graph.issues.append(Issue(
                rel,
                f"Ambiguous module name '{module}': multiple source files map to this import name; "
                "imports to it are omitted.",
            ))
        else:
            module_paths[module] = module_id
            module_rel_paths[module] = rel
        module_ids_by_path[rel] = module_id
        module_names_by_path[rel] = module
        file_id = f"file:{rel}"
        graph.nodes.append(Node(file_id, "file", path.name, rel))
        graph.nodes.append(Node(module_id, "module", module_label, rel))
        graph.edges.append(Edge(file_id, module_id, "defines"))
        package_id = package_ids.get(path.parent)
        if package_id:
            graph.edges.append(Edge(package_id, module_id, "contains"))
        try:
            with tokenize.open(path) as source_file:
                source = source_file.read()
            tree = ast.parse(source, filename=rel)
        except (SyntaxError, UnicodeDecodeError, OSError) as exc:
            graph.issues.append(Issue(rel, str(exc), getattr(exc, "lineno", None)))
            continue

        complexity = ComplexityVisitor()
        complexity.visit(tree)
        parsed.append((path, module, tree, len(source.splitlines()), complexity.complexity))
        visitor = SymbolVisitor(rel, module_id)
        visitor.visit(tree)
        graph.nodes.extend(visitor.nodes)
        graph.edges.extend(visitor.edges)
        function_visitor = FunctionMetricVisitor(rel)
        function_visitor.visit(tree)
        function_metrics.extend(function_visitor.metrics)

    known = set(module_paths)
    adjacency: dict[str, set[str]] = defaultdict(set)
    for path, module, tree, _, _ in parsed:
        source_rel = path.relative_to(base).as_posix()
        source_id = module_ids_by_path[source_rel]
        for imported in sorted(_resolve_imports(tree, module, known, path.name == "__init__.py")):
            target_rel = module_rel_paths[imported]
            graph.edges.append(Edge(source_id, module_paths[imported], "imports"))
            adjacency[source_rel].add(target_rel)

    display_names = {
        rel: (f"{module}@{rel}" if len(module_names[module]) > 1 else module)
        for rel, module in module_names_by_path.items()
    }
    cycles = [
        sorted(display_names[rel] for rel in component)
        for component in _find_cycles(adjacency)
    ]
    cycles.sort()
    dependents_by_module: dict[str, set[str]] = defaultdict(set)
    for source, targets in adjacency.items():
        for target in targets:
            dependents_by_module[target].add(source)

    module_metrics = []
    for path, _module, _, lines, complexity in parsed:
        rel = path.relative_to(base).as_posix()
        imports = adjacency.get(rel, set())
        dependents = dependents_by_module.get(rel, set())
        module_metrics.append({
            "module": display_names[rel],
            "path": rel,
            "lines": lines,
            "complexity": complexity,
            "imports": len(imports),
            "imported_by": len(dependents),
            "isolated": not imports and not dependents,
        })

    graph.analysis = {
        "modules": sorted(module_metrics, key=lambda item: item["module"]),
        "cycles": cycles,
        "isolated_modules": sorted(item["module"] for item in module_metrics if item["isolated"]),
        "most_dependent": sorted(
            module_metrics, key=lambda item: (-item["imports"], item["module"])
        )[:10],
        "most_imported": sorted(
            module_metrics, key=lambda item: (-item["imported_by"], item["module"])
        )[:10],
        "total_lines": sum(item["lines"] for item in module_metrics),
        "average_complexity": (
            round(sum(item["complexity"] for item in module_metrics) / len(module_metrics), 2)
            if module_metrics else 0
        ),
        "functions": sorted(
            function_metrics, key=lambda item: (str(item["path"]), int(item["line"]))
        ),
        "average_function_complexity": (
            round(
                sum(int(item["complexity"]) for item in function_metrics) / len(function_metrics),
                2,
            )
            if function_metrics else 0
        ),
        "max_function_complexity": max(
            (int(item["complexity"]) for item in function_metrics), default=0
        ),
        "boundary_violations": [],
    }
    graph.nodes.sort(key=lambda item: (item.kind, item.path, item.line or 0, item.label))
    graph.edges.sort(key=lambda item: (item.kind, item.source, item.target))
    return graph
