from pathlib import Path

import pytest

from codeatlas.rules import evaluate_boundary_rules
from codeatlas.scanner import scan_repository


def test_reports_forbidden_architecture_dependency(tmp_path: Path) -> None:
    domain = tmp_path / "app" / "domain"
    infrastructure = tmp_path / "app" / "infrastructure"
    domain.mkdir(parents=True)
    infrastructure.mkdir(parents=True)
    (domain / "__init__.py").write_text("", encoding="utf-8")
    (domain / "service.py").write_text(
        "from app.infrastructure import database\n", encoding="utf-8"
    )
    (infrastructure / "__init__.py").write_text("", encoding="utf-8")
    (infrastructure / "database.py").write_text("def connect(): pass\n", encoding="utf-8")

    graph = scan_repository(tmp_path)
    violations = evaluate_boundary_rules(graph, [{
        "name": "domain must not depend on infrastructure",
        "source": "app.domain.*",
        "forbidden_targets": ["app.infrastructure.*"],
    }])

    assert len(violations) == 1
    assert violations[0]["source"] == "app.domain.service"
    assert violations[0]["target"] == "app.infrastructure.database"


def test_rejects_invalid_boundary_rule(tmp_path: Path) -> None:
    graph = scan_repository(tmp_path)
    with pytest.raises(ValueError, match="source glob"):
        evaluate_boundary_rules(graph, [{"name": "missing source", "forbidden_targets": ["x"]}])


def test_boundary_rule_without_matching_import_is_clean(tmp_path: Path) -> None:
    source = tmp_path / "app"
    source.mkdir()
    (source / "domain.py").write_text("VALUE = 1\n", encoding="utf-8")
    graph = scan_repository(tmp_path)
    violations = evaluate_boundary_rules(graph, [{
        "name": "no infrastructure imports",
        "source": "app.*",
        "forbidden_targets": ["app.infrastructure.*"],
    }])
    assert violations == []
