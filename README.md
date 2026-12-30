# CodeAtlas

**Turn a Python repository into an explorable map of its architecture.**

CodeAtlas is a lightweight, local-first static analysis tool. It scans Python source files without importing or executing them, extracts modules, classes, functions and import relationships, then exports a portable JSON graph and a self-contained interactive HTML report.

> Status: early development (0.1.0). Python analysis is supported; additional languages are on the roadmap.

## Why CodeAtlas?

Understanding an unfamiliar codebase often means opening files one by one and mentally reconstructing how modules connect. CodeAtlas automates the first pass:

- **Repository overview:** see source files, modules, classes and functions in one graph.
- **Import map:** inspect internal module dependencies and identify highly connected modules.
- **Symbol inventory:** search for classes and functions, with source locations.
- **Portable output:** generate JSON for integrations and a single HTML file for sharing.
- **Safe by design:** source files are parsed with Python's AST; project code is never imported or executed.

CodeAtlas is an architecture discovery aid, not a security scanner or a replacement for tests and code review.

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\Scripts\Activate.ps1

python -m pip install -e .
codeatlas scan . --html codeatlas-report.html --json codeatlas-graph.json
```

Open `codeatlas-report.html` in a browser. No server, account, API key or network connection is required.

To run from a source checkout without installing:

```bash
python -m codeatlas scan . --html report.html
```

## CLI

```text
codeatlas scan PATH [--html FILE] [--json FILE] [--exclude PATTERN ...] [--max-file-size BYTES]
```

Examples:

```bash
# Analyze the current project
codeatlas scan .

# Skip generated and vendor directories
codeatlas scan ./src --exclude "*/generated/*" --exclude "*/vendor/*"

# Produce both machine-readable and visual outputs
codeatlas scan . --html report.html --json graph.json
```

Default HTML output: `codeatlas-report.html`.

The scanner ignores common virtual environments, caches, build outputs and hidden directories by default. Symlinked directories are not followed. Files larger than 1 MB are skipped by default.

## What is extracted?

| Element | Description |
|---|---|
| File | A Python source file, represented as a graph node |
| Module | A dotted module name inferred from its path |
| Class | Class declarations, including line numbers |
| Function | Top-level and class methods, including line numbers |
| Import | `import` and `from ... import ...` relationships |
| Parse issue | Syntax or decoding errors, reported without stopping the scan |

Internal import edges are inferred from the repository's discovered module names. External imports are retained as metadata but are not drawn as internal graph edges.

## Output format

The JSON export uses schema version `1`. It contains `nodes`, `edges`, `summary` and `issues`. Node IDs are stable for a given relative path and symbol name, but may change when files are renamed.

Example:

```json
{
  "schema_version": 1,
  "root": ".",
  "summary": {
    "files": 1,
    "modules": 1,
    "classes": 0,
    "functions": 1,
    "internal_imports": 0,
    "issues": 0
  },
  "nodes": [],
  "edges": [],
  "issues": []
}
```

## Development

```bash
python -m pip install -e ".[dev]"
pytest
ruff check .
ruff format --check .
```

Contributions are welcome. Please open an issue before making large or breaking changes. See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).

## Current limitations

- Python source files only.
- Import resolution is static and intentionally conservative; dynamic imports and runtime plugin loading are not resolved.
- The graph represents module-level imports and declared symbols, not runtime call traces.
- Namespace packages and complex import layouts may be represented approximately.
- HTML graph layout is a lightweight built-in renderer; very large repositories may be easier to inspect via JSON.

## Roadmap

- [ ] Add TypeScript / JavaScript parsing behind a parser interface.
- [ ] Add package and directory-level graph views.
- [ ] Add configurable architectural boundary rules.
- [ ] Add graph filtering and export formats such as Graphviz DOT.
- [ ] Add optional Git history overlays.
- [ ] Improve handling of namespace packages and re-exports.

## License

MIT. See [LICENSE](LICENSE).
