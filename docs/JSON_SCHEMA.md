# JSON graph format (schema version 1)

Top-level fields:

- `schema_version`: integer, currently `1`.
- `root`: absolute path scanned on the generating machine.
- `summary`: counts for files, modules, classes, functions, internal imports and issues.
- `nodes`: graph nodes.
- `edges`: directed relationships.
- `issues`: parse/read issues.

Node fields: `id`, `kind`, `label`, `path`, optional `line`, optional `qualified_name`.

Edge fields: `source`, `target`, `kind`.

Issue fields: `path`, `message`, optional `line`.

Consumers should check `schema_version` before relying on this structure. The `root` field may contain a local filesystem path and should be removed or normalized before publishing reports from private workspaces.
