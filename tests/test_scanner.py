from pathlib import Path

from codeatlas.scanner import scan_repository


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
    graph = scan_repository(tmp_path)
    assert graph.to_dict()["summary"]["files"] == 1


def test_respects_custom_excludes(tmp_path: Path) -> None:
    (tmp_path / "keep.py").write_text("x = 1\n", encoding="utf-8")
    generated = tmp_path / "generated"
    generated.mkdir()
    (generated / "build.py").write_text("x = 2\n", encoding="utf-8")
    graph = scan_repository(tmp_path, ("generated/*",))
    assert graph.to_dict()["summary"]["files"] == 1
