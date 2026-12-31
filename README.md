# CodeAtlas

**Turn a Python repository into an explorable map of its architecture.**

CodeAtlas is a lightweight, local-first static analysis tool. It scans Python source files without importing or executing them, extracts files, directories, packages, modules, classes, functions and internal import relationships, then exports a JSON graph, a self-contained HTML report and a Graphviz DOT dependency graph.

> Status: 0.9.0 release-candidate development. Python is the supported analysis language for the 1.0 line.

## What it helps you see

- **Repository structure:** expandable directory → package → module → class/function hierarchy.
- **Dependency graph:** interactive module graph with selectable nodes, zoom and pan.
- **Circular dependencies:** strongly connected module groups.
- **Architecture metrics:** source lines, module and function complexity, dependency counts, isolated modules and configurable boundary violations.
- **Hotspots:** modules with the most outgoing or incoming dependencies.
- **Portable output:** JSON schema v3, standalone HTML and Graphviz DOT.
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
codeatlas scan . --html codeatlas-report.html --json codeatlas-graph.json --dot codeatlas-dependencies.dot
```

Open `codeatlas-report.html` in a browser. No server, account, API key or network connection is required. The DOT file can be rendered with Graphviz:

```bash
dot -Tsvg codeatlas-dependencies.dot -o dependencies.svg
```

To run from a source checkout without installing:

```bash
python -m codeatlas scan . --html report.html
```

## CLI

```text
codeatlas [--version]
codeatlas scan PATH [--html FILE] [--json FILE] [--dot FILE] [--exclude PATTERN ...] [--max-file-size BYTES] [--rules FILE] [--fail-on-issues] [--fail-on-violations]
```

Examples:

```bash
# HTML report only
codeatlas scan .

# All three output formats
codeatlas scan ./src --html report.html --json graph.json --dot dependencies.dot

# Exclude generated and vendored sources
codeatlas scan . --exclude "*/generated/*" --exclude "*/vendor/*"

# Enforce architecture boundaries
codeatlas scan . --rules boundary-rules.json --fail-on-violations
```

The HTML report is always generated; JSON and DOT are optional. Default HTML output: `codeatlas-report.html`.

The scanner ignores common virtual environments, caches, build outputs and hidden directories by default. Symlinked files are skipped. Files larger than 1 MB are skipped by default.

## Exploring the HTML report

- Use **Hierarchy** to expand and collapse the repository structure.
- Use **Search results** to filter all discovered nodes by name, symbol or path.
- Select a module to inspect its imports, dependents and available metrics.
- Select a node in the graph; use the mouse wheel to zoom and drag empty space to pan.
- Use **Fit graph** to fit the module graph into the viewport.
- Use **Download DOT** to export the visible module dependency graph.

The report is a single offline HTML file. It does not load external scripts, fonts or services.

## Analysis details

### Import resolution

CodeAtlas resolves common absolute and relative imports against modules discovered in the scanned repository. For `from package import name`, it prefers a matching internal submodule and otherwise falls back to the nearest known package/module. This also supports common re-export patterns and implicit namespace-package layouts.

Resolution is deliberately conservative. Dynamic imports, runtime plugin loading, and imports that cannot be mapped confidently are not represented as internal edges.

### Dependency cycles

Circular dependencies are found using strongly connected components. Each reported cycle group contains two or more module names that are mutually reachable through internal import edges.

### Complexity

Complexity is reported at both module and function level. The estimate is lightweight. It starts at 1 and adds for common branching constructs and boolean operators. It is useful for rough architectural comparison, not as a full per-function McCabe complexity report.

## JSON schema v3

The JSON export contains summary, nodes, edges, issues and analysis. Analysis includes module and function complexity metrics, dependency cycles, isolated modules, dependency hotspots, total source lines and average complexity. Schema v3 is documented in docs/JSON_SCHEMA.md.

See [docs/JSON_SCHEMA.md](docs/JSON_SCHEMA.md) for field definitions, [docs/API.md](docs/API.md) for the public Python API, [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) for the scan pipeline, [docs/BOUNDARY_RULES.md](docs/BOUNDARY_RULES.md) for dependency boundary checks and [docs/PERFORMANCE.md](docs/PERFORMANCE.md) for benchmarking and [docs/RELEASE.md](docs/RELEASE.md) for the release process.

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
- Static import resolution cannot infer runtime or dynamic dependencies.
- The module graph is designed for interactive exploration; very large repositories may be easier to inspect via JSON or Graphviz.
- Re-export semantics and complex import layouts can be ambiguous without executing code.

## Roadmap

- [x] Function-level complexity metrics.
- [x] Configurable architectural boundary rules.
- [x] Stable Python API and JSON schema v3.
- [ ] Cross-platform validation on Windows, macOS and Linux.
- [ ] PyPI distribution and verified installation workflow.
- [ ] TypeScript / JavaScript support is intentionally deferred until after 1.0.

## License

MIT. See [LICENSE](LICENSE).
