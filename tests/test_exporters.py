import json
from pathlib import Path

from codeatlas.exporters import write_html, write_json
from codeatlas.scanner import scan_repository


def test_exports_json_and_html(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text("def main():\n    return 1\n", encoding="utf-8")
    graph = scan_repository(tmp_path)
    json_path = write_json(graph, tmp_path / "out" / "graph.json")
    html_path = write_html(graph, tmp_path / "out" / "index.html")

    payload = json.loads(json_path.read_text(encoding="utf-8"))
    assert payload["schema_version"] == 2
    assert payload["summary"]["functions"] == 1
    assert "analysis" in payload
    page = html_path.read_text(encoding="utf-8")
    assert "CodeAtlas" in page
    assert "canvas" in page
