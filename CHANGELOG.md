# Changelog

All notable changes to CodeAtlas are documented here.

## [Unreleased]

No changes yet.

## [1.0.0] - Unreleased

### Added
- Stable public Python API: scan_repository and evaluate_boundary_rules.
- JSON graph schema v3 and a machine-readable JSON Schema validated in the test suite.
- Per-function complexity metrics, including nested functions and nested symbol hierarchy.
- Configurable module import boundary rules from JSON, with CI-friendly failure mode.
- Reproducible synthetic benchmark for scan time and peak memory.
- Python source encoding-cookie support and explicit oversized-file diagnostics.
- Iterative strongly connected component detection for deep dependency graphs.
- CLI diagnostics for scan issues and architecture boundary violations.

### Changed
- Stable HTML report with module/function complexity metrics and boundary violation summary.
- More reliable dependency metrics for ambiguous module names.
- Improved relative-import resolution and deterministic graph output.
- Cross-platform CI for Python 3.10–3.13, with Linux full matrix and Windows/macOS endpoint coverage.
- CI now validates wheel/sdist metadata and installs the built wheel before smoke-testing the CLI.

### Validation
- 26 automated tests.
- Ruff lint.
- Linux: Python 3.10, 3.11, 3.12 and 3.13.
- Windows and macOS: Python 3.10 and 3.13.
- Build, twine check and installed wheel CLI smoke test.

### Scope
- Python remains the only supported analyzer in 1.0. JavaScript and TypeScript support are deferred.
- Static import analysis does not execute code and cannot resolve runtime/dynamic imports.

## [0.9.0rc1] - Validation candidate

The pre-release validation build passed the full test, lint, packaging and cross-platform matrix. It was merged into main as the 1.0.0 release candidate baseline.

## [0.5.0] - 2026-12-31

### Added
- Directory and package nodes, including implicit namespace-package directories.
- Improved conservative resolution of absolute and relative internal imports.
- Strongly connected component analysis for circular module dependencies.
- Per-module source-line, estimated complexity, import and dependent metrics.
- Lists of isolated, highly dependent and highly imported modules.
- JSON schema version 2 with architecture analysis and expanded summary counts.
- Interactive offline HTML explorer with hierarchy, search, selectable dependency graph and module details.
- Graphviz DOT export through the Python API and CLI.

### Changed
- Scanner and exporter test coverage expanded for cycles, namespace packages, hierarchy, metrics and output formats.

### Notes
- Complexity is a lightweight module-level estimate, not a full per-function McCabe audit.
- Import resolution remains static and conservative; runtime/dynamic imports are not resolved.

## [0.1.0] - 2026-12-30

### Added
- Initial Python static scanner for files, modules, classes and functions.
- Conservative internal import relationship detection.
- JSON graph export and self-contained interactive HTML report.
- CLI, automated tests, CI workflow and contributor documentation.
