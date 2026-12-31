# JSON graph format (schema version 3)

CodeAtlas emits a versioned JSON document. The machine-readable JSON Schema is available at [schemas/codeatlas-v3.schema.json](../schemas/codeatlas-v3.schema.json). Consumers should check schema_version before reading fields and should tolerate additional fields in future compatible releases.

## Top-level fields

- schema_version: integer, currently 3.
- root: absolute path scanned on the generating machine.
- summary: counts for files, directories, packages, modules, classes, functions, internal imports, dependency cycles, isolated modules and issues.
- nodes: graph nodes.
- edges: directed relationships.
- issues: parse, read and file-size issues.
- analysis: derived architecture metrics.

## Nodes

Node fields: id, kind, label, path, optional line, optional qualified_name.
Kinds include file, directory, package, module, class and function.

## Edges

Edge fields: source, target, kind.
- defines: file to module.
- contains: directory/package to child, or module/class to declared symbol.
- imports: importing module to imported internal module.

## Issues

Issue fields: path, message, optional line. Oversized files and files that cannot be read or parsed are reported here.

## Analysis

- modules: per-module path, source line count, estimated complexity, import count, dependent count and isolated flag.
- functions: per-function qualified name, path, start/end line and estimated cyclomatic complexity. Nested functions are included.
- cycles: strongly connected components containing two or more modules.
- isolated_modules: modules with no resolved internal imports and no dependents.
- most_dependent: up to ten modules with the largest outgoing import count.
- most_imported: up to ten modules with the largest incoming dependency count.
- total_lines: total parsed source lines.
- average_complexity: average module-level estimate, rounded to two decimals.
- average_function_complexity: average function-level estimate, rounded to two decimals.
- max_function_complexity: highest function-level estimate, or zero when no functions are found.
- boundary_violations: array of configured rule violations. Each entry contains rule, source/source_path and target/target_path. It is empty when no rules are supplied or no imports violate them.

Complexity starts at 1 and adds for common branching constructs and boolean operators. It is an architectural indicator, not a substitute for a dedicated complexity tool.

## Export formats

- JSON: machine-readable complete graph and analysis payload.
- HTML: self-contained offline explorer with hierarchy, search, graph, details and summary metrics.
- DOT: directed Graphviz graph containing module nodes and internal import edges.

The root field may contain a local filesystem path and should be removed or normalized before publishing reports from private workspaces.
