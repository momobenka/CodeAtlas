from pathlib import Path

from codeatlas.scanner import _find_cycles, scan_repository


def test_finds_symbols_and_internal_imports(tmp_path: Path) -> None:
    package = tmp_path / "sample"
    package.mkdir()
    (package / "__init__.py").write_text("from .core import Greeter\n", encoding="utf-8")
    (package / "core.py").write_text(
        "class Greeter:\n    def hello(self):\n        return 'hello'\n\n"
        "def make_greeter():\n    return Greeter()\n",
        encoding="utf-8",
    )
    graph = scan_repository(tmp_path)
    kinds = [node.kind for node in graph.nodes]
    assert kinds.count("file") == 2
    assert kinds.count("module") == 2
    assert kinds.count("class") == 1
    assert kinds.count("function") == 2
    assert any(edge.kind == "imports" for edge in graph.edges)


def test_reports_syntax_errors_without_aborting(tmp_path: Path) -> None:
    (tmp_path / "broken.py").write_text("def unfinished(:\n", encoding="utf-8")
    graph = scan_repository(tmp_path)
    assert len(graph.issues) == 1
    assert graph.issues[0].line == 1


def test_ignores_virtual_environments_and_hidden_directories(tmp_path: Path) -> None:
    (tmp_path / "main.py").write_text("def run(): pass\n", encoding="utf-8")
    hidden = tmp_path / ".venv"
    hidden.mkdir()
    (hidden / "ignored.py").write_text("def hidden(): pass\n", encoding="utf-8")
    assert scan_repository(tmp_path).to_dict()["summary"]["files"] == 1


def test_respects_custom_excludes(tmp_path: Path) -> None:
    (tmp_path / "keep.py").write_text("x = 1\n", encoding="utf-8")
    generated = tmp_path / "generated"
    generated.mkdir()
    (generated / "build.py").write_text("x = 2\n", encoding="utf-8")
    assert scan_repository(tmp_path, ("generated/*",)).to_dict()["summary"]["files"] == 1


def test_detects_cycles_and_reports_module_metrics(tmp_path: Path) -> None:
    (tmp_path / "alpha.py").write_text("import beta\nif True:\n    pass\n", encoding="utf-8")
    (tmp_path / "beta.py").write_text("import alpha\n", encoding="utf-8")
    graph = scan_repository(tmp_path)
    assert graph.analysis["cycles"] == [["alpha", "beta"]]
    alpha = next(item for item in graph.analysis["modules"] if item["module"] == "alpha")
    assert alpha["imports"] == 1
    assert alpha["imported_by"] == 1
    assert alpha["complexity"] == 2


def test_resolves_relative_imports_in_namespace_packages(tmp_path: Path) -> None:
    package = tmp_path / "namespace_pkg"
    (package / "sub").mkdir(parents=True)
    (package / "sub" / "worker.py").write_text("from .. import service\n", encoding="utf-8")
    (package / "service.py").write_text("VALUE = 1\n", encoding="utf-8")
    graph = scan_repository(tmp_path)
    assert any(
        edge.kind == "imports"
        and edge.source == "module:namespace_pkg.sub.worker"
        and edge.target == "module:namespace_pkg.service"
        for edge in graph.edges
    )


def test_json_summary_includes_architecture_analysis(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("def main():\n    return 1\n", encoding="utf-8")
    payload = scan_repository(tmp_path).to_dict()
    assert payload["schema_version"] == 3
    assert payload["summary"]["modules"] == 1
    assert payload["analysis"]["total_lines"] == 2
    assert payload["analysis"]["functions"][0]["name"] == "main"
    assert payload["analysis"]["functions"][0]["complexity"] == 1
    assert payload["analysis"]["boundary_violations"] == []


def test_builds_directory_and_package_hierarchy(tmp_path: Path) -> None:
    nested = tmp_path / "src" / "demo"
    nested.mkdir(parents=True)
    (nested / "app.py").write_text("VALUE = 1\n", encoding="utf-8")
    graph = scan_repository(tmp_path)
    ids = {node.id for node in graph.nodes}
    assert "directory:src" in ids
    assert "directory:src/demo" in ids
    assert "package:src.demo" in ids
    assert any(
        edge.source == "package:src.demo" and edge.target == "module:src.demo.app"
        for edge in graph.edges
    )


def test_root_init_file_has_a_stable_module_name(tmp_path: Path) -> None:
    (tmp_path / "__init__.py").write_text("VALUE = 1\n", encoding="utf-8")
    graph = scan_repository(tmp_path)
    assert any(node.id == f"module:{tmp_path.name}" for node in graph.nodes)
    assert graph.analysis["modules"][0]["module"] == tmp_path.name


def test_ambiguous_module_names_do_not_overwrite_nodes(tmp_path: Path) -> None:
    package = tmp_path / "sample"
    package.mkdir()
    (package / "__init__.py").write_text("VALUE = 1\n", encoding="utf-8")
    (tmp_path / "sample.py").write_text("VALUE = 2\n", encoding="utf-8")
    graph = scan_repository(tmp_path)
    module_nodes = [node for node in graph.nodes if node.kind == "module"]
    assert len(module_nodes) == 2
    assert len({node.id for node in module_nodes}) == 2
    assert any("Ambiguous module name 'sample'" in issue.message for issue in graph.issues)


def test_handles_invalid_root_and_file_size_limit(tmp_path: Path) -> None:
    large = tmp_path / "large.py"
    large.write_text("x = 'this file is larger than a tiny limit'\n", encoding="utf-8")
    try:
        scan_repository(large)
    except ValueError:
        pass
    else:
        raise AssertionError("Expected ValueError for a file root")
    graph = scan_repository(tmp_path, max_file_size=4)
    assert graph.to_dict()["summary"]["files"] == 0


def test_reads_python_source_encoding_cookie(tmp_path: Path) -> None:
    source = tmp_path / "encoded.py"
    source.write_bytes("# -*- coding: cp1252 -*-\nname = 'caf\xe9'\n".encode("cp1252"))
    graph = scan_repository(tmp_path)
    assert graph.to_dict()["summary"]["files"] == 1
    assert graph.issues == []


def test_cycle_detection_handles_deep_dependency_graph() -> None:
    size = 1800
    adjacency = {f"module_{index}": {f"module_{index + 1}"} for index in range(size - 1)}
    adjacency[f"module_{size - 1}"] = {"module_0"}
    cycles = _find_cycles(adjacency)
    assert len(cycles) == 1
    assert len(cycles[0]) == size


def test_function_complexity_excludes_nested_function_body(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text(
        "def outer():\n"
        "    def inner():\n"
        "        if True:\n"
        "            return 1\n"
        "    return inner()\n",
        encoding="utf-8",
    )
    graph = scan_repository(tmp_path)
    metrics = graph.analysis["functions"]
    assert [item["name"] for item in metrics] == ["outer", "outer.inner"]
    assert metrics[0]["complexity"] == 1
    assert metrics[1]["complexity"] == 2
    assert any(node.qualified_name == "outer.inner" for node in graph.nodes)


def test_oversized_files_are_reported(tmp_path: Path) -> None:
    (tmp_path / "large.py").write_text("value = 123456789\n", encoding="utf-8")
    graph = scan_repository(tmp_path, max_file_size=4)
    assert graph.to_dict()["summary"]["files"] == 0
    assert "larger than the 4-byte limit" in graph.issues[0].message


def test_scanner_never_executes_analyzed_source(tmp_path: Path) -> None:
    marker = tmp_path / "should-not-exist.txt"
    source = tmp_path / "danger.py"
    source.write_text(
        "from pathlib import Path\\n"
        f"Path({str(marker)!r}).write_text('executed')\\n",
        encoding="utf-8",
    )
    scan_repository(tmp_path)
    assert not marker.exists()
