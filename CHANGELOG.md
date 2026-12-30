# Changelog

All notable changes to CodeAtlas are documented here.

## [0.5.0] - Unreleased

### Added
- Directory and package nodes, including implicit namespace-package directories.
- Improved conservative resolution of absolute and relative internal imports.
- Strongly connected component analysis for circular module dependencies.
- Per-module metrics: source lines, estimated cyclomatic complexity, imports and dependents.
- Lists of isolated, highly dependent and highly imported modules.
- JSON schema version 2 with architecture analysis and expanded summary counts.
- CI execution on the v0.5.0 feature branch.

### Changed
- Project version advanced to 0.5.0.
- Scanner test coverage expanded for cycles, namespace packages, hierarchy and metrics.

### Notes
- Complexity is a lightweight module-level estimate, not a full function-level complexity audit.
- Import resolution remains static and conservative; runtime/dynamic imports are not resolved.
- The HTML report and CLI are being expanded in subsequent 0.5.x work.

## [0.1.0] - 2026-12-30

### Added
- Initial Python static scanner for files, modules, classes and functions.
- Conservative internal import relationship detection.
- JSON graph export and self-contained interactive HTML report.
- CLI, automated tests, CI workflow and contributor documentation.
