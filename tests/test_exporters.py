import json
from pathlib import Path

from codeatlas.exporters import write_dot, write_html, write_json
from codeatlas.models import Graph, Node
from codeatlas.scanner import scan_repository


def test_exports_json_html_and_dot(tmp_path: Path) -> None:
    package = tmp_path / "sample"
    package.mkdir()
    (package / "__init__.py").write_text("from .core import Greeter\n", encoding="utf-8")
    (package / "core.py").write_text(
        "class Greeter:\n    def hello(self):\n        return 'hello'\n",
        encoding="utf-8",
    )
    graph = scan_repository(tmp_path)
    json_path = write_json(graph, tmp_path / "out" / "graph.json")
    html_path = write_html(graph, tmp_path / "out" / "index.html")
    dot_path = write_dot(graph, tmp_path / "out" / "graph.dot")

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == 3
    assert payload["summary"]["functions"] == 1
    assert "analysis" in payload
    assert "functions" in payload["analysis"]

    page = html_path.read_text(encoding="utf-8")
    assert "CodeAtlas" in page
    assert "Repository explorer" in page
    assert "Dependency graph" in page
    assert "download-dot" in page
    assert "canvas" in page

    dot = dot_path.read_text(encoding="utf-8")
    assert dot.startswith("digraph CodeAtlas")
    assert '"module:sample"' in dot
    assert '"module:sample.core"' in dot
    assert "->" in dot


def test_dot_escapes_module_names(tmp_path: Path) -> None:
    graph = Graph(
        root=str(tmp_path),
        nodes=[Node('module:odd"name', "module", 'odd"name', 'odd"name.py')],
    )
    dot = write_dot(graph, tmp_path / "graph.dot").read_text(encoding="utf-8")
    assert r'"module:odd\"name" [label="odd\"name"];' in dot
