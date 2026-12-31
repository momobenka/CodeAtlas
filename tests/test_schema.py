import json
from pathlib import Path

from jsonschema import validate

from codeatlas import scan_repository


def test_graph_export_matches_published_json_schema(tmp_path: Path) -> None:
    (tmp_path / "app.py").write_text(
        "def main(value):\\n"
        "    if value:\\n"
        "        return value\\n"
        "    return None\\n",
        encoding="utf-8",
    )
    schema_path = Path(__file__).resolve().parents[1] / "schemas" / "codeatlas-v3.schema.json"
    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    payload = scan_repository(tmp_path).to_dict()

    validate(instance=payload, schema=schema)
