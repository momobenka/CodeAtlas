from pathlib import Path

from codeatlas.scanner import scan_repository


def test_codeatlas_repository_scans_cleanly_and_deterministically() -> None:
    repository = Path(__file__).resolve().parents[1]
    first = scan_repository(repository)
    second = scan_repository(repository)

    assert first.to_dict()["summary"]["files"] >= 10
    assert first.issues == []
    assert first.to_dict() == second.to_dict()
