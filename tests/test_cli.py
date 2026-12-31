from pathlib import Path

from codeatlas.cli import main


def test_cli_writes_html_json_and_dot(tmp_path: Path, capsys) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "app.py").write_text("def main():\n    return 42\n", encoding="utf-8")
    html = tmp_path / "report.html"
    json_file = tmp_path / "graph.json"
    dot = tmp_path / "graph.dot"

    exit_code = main([
        "scan", str(source),
        "--html", str(html),
        "--json", str(json_file),
        "--dot", str(dot),
    ])

    output = capsys.readouterr().out
    assert exit_code == 0
    assert html.is_file()
    assert json_file.is_file()
    assert dot.is_file()
    assert "DOT graph:" in output
    assert "Dependency cycles: 0" in output


def test_cli_fail_on_issues_returns_nonzero(tmp_path: Path) -> None:
    source = tmp_path / "source"
    source.mkdir()
    (source / "broken.py").write_text("def unfinished(:\\n", encoding="utf-8")
    exit_code = main([
        "scan", str(source), "--html", str(tmp_path / "report.html"), "--fail-on-issues"
    ])
    assert exit_code == 1
