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


def test_cli_enforces_boundary_rules(tmp_path: Path) -> None:
    source = tmp_path / "source"
    domain = source / "app" / "domain"
    infrastructure = source / "app" / "infrastructure"
    domain.mkdir(parents=True)
    infrastructure.mkdir(parents=True)
    (domain / "__init__.py").write_text("", encoding="utf-8")
    (domain / "service.py").write_text(
        "from app.infrastructure import database\\n", encoding="utf-8"
    )
    (infrastructure / "__init__.py").write_text("", encoding="utf-8")
    (infrastructure / "database.py").write_text("VALUE = 1\\n", encoding="utf-8")
    rules = tmp_path / "rules.json"
    rules.write_text(
        '{"rules":[{"name":"domain boundary","source":"app.domain.*",'
        '"forbidden_targets":["app.infrastructure.*"]}]}',
        encoding="utf-8",
    )

    exit_code = main([
        "scan", str(source), "--html", str(tmp_path / "report.html"),
        "--rules", str(rules), "--fail-on-violations",
    ])

    assert exit_code == 1
