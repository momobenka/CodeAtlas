"""Static Python source scanner. Scanned code is parsed, never imported or executed."""

from __future__ import annotations

import ast
import fnmatch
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
    """Collect declared classes and functions without descending into nested scopes twice."""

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
        self.edges.append(Edge(self.module_id, symbol_id, "contains"))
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
        # Do not inspect function bodies: nested declarations are implementation details
        # and are deliberately excluded from this first version's symbol inventory.

    visit_FunctionDef = _visit_function
    visit_AsyncFunctionDef = _visit_function


def _resolve_imports(tree: ast.Module, current: str, known: set[str], is_package: bool = False) -> set[str]:
    resolved: set[str] = set()
    package = current.split(".") if is_package else current.split(".")[:-1]
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            candidates = [alias.name for alias in node.names]
        elif isinstance(node, ast.ImportFrom):
            base_parts = package.copy()
            if node.level:
                remove = max(0, node.level - 1)
                if remove:
                    base_parts = base_parts[:-remove]
                base_parts.append(node.module or "")
                base = ".".join(part for part in base_parts if part)
            else:
                base = node.module or ""
            candidates = [base] if base else []
            candidates.extend(f"{base}.{alias.name}" for alias in node.names if alias.name != "*")
        else:
            continue
        for candidate in candidates:
            parts = candidate.split(".")
            for end in range(len(parts), 0, -1):
                prefix = ".".join(parts[:end])
                if prefix in known and prefix != current:
                    resolved.add(prefix)
                    break
    return resolved


def scan_repository(
    root: str | Path,
    exclude: tuple[str, ...] = (),
    max_file_size: int = 1_000_000,
) -> Graph:
    """Scan a directory and return a graph of Python modules, symbols and imports."""
    base = Path(root).expanduser().resolve()
    if not base.exists() or not base.is_dir():
        raise ValueError(f"Not a directory: {base}")

    graph = Graph(root=str(base))
    patterns = tuple(exclude)
    source_files: list[Path] = []

    for path in sorted(base.rglob("*.py")):
        relative = path.relative_to(base)
        rel = relative.as_posix()
        if any(part.startswith(".") or part in DEFAULT_IGNORES for part in relative.parts):
            continue
        if _is_excluded(rel, patterns):
            continue
        try:
            if path.is_symlink() or path.stat().st_size > max_file_size:
                continue
        except OSError as exc:
            graph.issues.append(Issue(rel, f"Could not inspect file: {exc}"))
            continue
        source_files.append(path)

    module_paths: dict[str, str] = {}
    parsed: list[tuple[Path, str, ast.Module]] = []

    for path in source_files:
        rel = path.relative_to(base).as_posix()
        module = _module_name(path.relative_to(base))
        module_id = f"module:{module or path.stem}"
        file_id = f"file:{rel}"
        graph.nodes.append(Node(file_id, "file", path.name, rel))
        graph.nodes.append(Node(module_id, "module", module or path.stem, rel))
        graph.edges.append(Edge(file_id, module_id, "defines"))
        module_paths[module] = module_id
        try:
            source = path.read_text(encoding="utf-8")
            tree = ast.parse(source, filename=rel)
        except (SyntaxError, UnicodeDecodeError, OSError) as exc:
            line = getattr(exc, "lineno", None)
            graph.issues.append(Issue(rel, str(exc), line))
            continue
        parsed.append((path, module, tree))
        visitor = SymbolVisitor(rel, module_id)
        visitor.visit(tree)
        graph.nodes.extend(visitor.nodes)
        graph.edges.extend(visitor.edges)

    known = set(module_paths)
    for path, module, tree in parsed:
        current_id = module_paths[module]
        is_package = path.name == "__init__.py"
        for imported in sorted(_resolve_imports(tree, module, known, is_package)):
            graph.edges.append(Edge(current_id, module_paths[imported], "imports"))

    graph.nodes.sort(key=lambda item: (item.kind, item.path, item.line or 0, item.label))
    graph.edges.sort(key=lambda item: (item.kind, item.source, item.target))
    return graph
