# CodeAtlas

**Turn a Python repository into an explorable map of its architecture.**

CodeAtlas is a lightweight, local-first static analysis tool. It scans Python source files without importing or executing them, extracts files, directories, packages, modules, classes, functions and internal import relationships, then exports a JSON graph and a self-contained HTML report.

> Status: early development (0.5.0). Python analysis is supported; additional languages are on the roadmap.

## What it helps you see

- **Repository structure:** directory → package → module → class/function hierarchy.
- **Dependency graph:** statically resolved internal imports.
- **Circular dependencies:** strongly connected module groups.
- **Architecture metrics:** source lines, estimated module complexity, dependency counts and isolated modules.
- **Hotspots:** modules with the most outgoing or incoming dependencies.
- **Portable output:** JSON schema v2 and a standalone HTML report.
- **Safe by design:** source files are parsed with Python's AST; project code is never imported or executed.

CodeAtlas is an architecture discovery aid, not a security scanner or a replacement for tests and code review.

## Quick start

Requires Python 3.10 or newer.

```bash
python -m venv .venv
# macOS / Linux
source .venv/bin/activate
# Windows PowerShell
# .venv\\Scripts\\Activate.ps1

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
codeatlas scan .
codeatlas scan ./src --exclude "*/generated/*" --exclude "*/vendor/*"
codeatlas scan . --html report.html --json graph.json
```

Default HTML output: `codeatlas-report.html`.

The scanner ignores common virtual environments, caches, build outputs and hidden directories by default. Symlinked files are skipped. Files larger than 1 MB are skipped by default.

## Analysis details

### Import resolution

CodeAtlas resolves common absolute and relative imports against modules discovered in the scanned repository. For `from package import name`, it prefers a matching internal submodule and otherwise falls back to the nearest known package/module. This also supports common re-export patterns and implicit namespace-package layouts.

Resolution is deliberately conservative. Dynamic imports, runtime plugin loading, and imports that cannot be mapped confidently are not represented as internal edges.

### Dependency cycles

Circular dependencies are found using strongly connected components. Each reported cycle group contains two or more module names that are mutually reachable through internal import edges.

### Complexity

The current metric is a lightweight module-level estimate. It starts at 1 and adds for common branching constructs and boolean operators. It is useful for rough architectural comparison, not as a full per-function McCabe complexity report.

## JSON schema v2

The JSON export contains `summary`, `nodes`, `edges`, `issues` and `analysis`. The analysis object includes per-module metrics, dependency cycles, isolated modules, most-dependent modules, most-imported modules, total source lines and average estimated complexity.

See [docs/JSON_SCHEMA.md](docs/JSON_SCHEMA.md) for field definitions and [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the scan pipeline.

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
- Import resolution is static and intentionally conservative.
- Complexity is currently estimated at module level.
- The HTML graph renderer is lightweight; very large repositories may be easier to inspect via JSON.
- Re-export semantics and complex import layouts can be ambiguous without executing code.

## Roadmap

- [ ] Expand HTML report with a full hierarchy explorer and architecture metrics.
- [ ] Add Graphviz DOT export.
- [ ] Add configurable architectural boundary rules.
- [ ] Add TypeScript / JavaScript parsing behind a parser interface.
- [ ] Add optional Git history overlays.

## License

MIT. See [LICENSE](LICENSE).
