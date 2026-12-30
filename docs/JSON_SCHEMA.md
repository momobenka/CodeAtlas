# JSON graph format (schema version 2)

Top-level fields:

- `schema_version`: integer, currently `2`.
- `root`: absolute path scanned on the generating machine.
- `summary`: counts for files, directories, packages, modules, classes, functions, internal imports, dependency cycles, isolated modules and issues.
- `nodes`: graph nodes.
- `edges`: directed relationships.
- `issues`: parse/read issues.
- `analysis`: derived architecture metrics.

## Nodes

Node fields: `id`, `kind`, `label`, `path`, optional `line`, optional `qualified_name`.

Kinds include `file`, `directory`, `package`, `module`, `class` and `function`.

## Edges

Edge fields: `source`, `target`, `kind`.

- `defines`: file → module.
- `contains`: directory/package → child, or module → class/function.
- `imports`: importing module → imported internal module.

## Issues

Issue fields: `path`, `message`, optional `line`.

## Analysis

- `modules`: per-module path, source line count, estimated complexity, import count, dependent count and isolated flag.
- `cycles`: strongly connected components containing two or more modules. Each component is a sorted list of dotted module names.
- `isolated_modules`: modules with no resolved internal imports and no dependents.
- `most_dependent`: up to ten modules with the largest outgoing import count.
- `most_imported`: up to ten modules with the largest incoming dependency count.
- `total_lines`: total parsed source lines.
- `average_complexity`: average of module-level estimates, rounded to two decimals.

## Export formats

- JSON: machine-readable complete graph and analysis payload.
- HTML: self-contained offline explorer with hierarchy, search, graph, details and summary metrics.
- DOT: directed Graphviz graph containing module nodes and internal import edges. DOT export omits non-module hierarchy nodes.

The complexity estimate starts at 1 per module and adds for common branching constructs and boolean operators. It is an architectural indicator, not a substitute for a dedicated complexity tool.

Consumers should check `schema_version` before relying on this structure. The `root` field may contain a local filesystem path and should be removed or normalized before publishing reports from private workspaces.
