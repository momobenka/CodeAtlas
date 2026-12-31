# Changelog

All notable changes to CodeAtlas are documented here.

## [Unreleased]

### Planned for 1.0.0
- Complete stability, real-repository and cross-platform validation.
- Verify package installation and publishing through PyPI.
- Finish API, CLI, schema and troubleshooting documentation.
- Publish a 0.9.0 release candidate before the stable 1.0.0 release.

## [0.9.0rc1] - Unreleased

### Added
- Function-level complexity metrics, including nested function reporting.
- Configurable module import boundary rules with JSON configuration and CI-friendly exit codes.
- Public Python API for repository scanning and boundary evaluation.
- Reproducible synthetic benchmark for scan time and peak memory.
- --fail-on-issues CLI option for automation.
- Python source encoding-cookie support.
- Explicit diagnostics for files skipped by the size limit.
- Iterative strongly connected component traversal to avoid recursion-depth failures.
- CI matrix for Python 3.10–3.13 on Linux and Python 3.10/3.13 on macOS and Windows.

### Changed
- JSON graph schema advanced to version 3.
- Function complexity is included in JSON and HTML report details.
- Ruff linting is checked in CI.
- A machine-readable JSON Schema v3 is published and validated in tests.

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
