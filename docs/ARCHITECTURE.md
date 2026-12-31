# Architecture

CodeAtlas 0.9.0 release candidate is split into four main layers.

```text
CLI (cli.py)
  └── Scanner (scanner.py)
        ├── file discovery and AST parsing
        ├── module/package and symbol discovery
        ├── conservative import resolution
        └── dependency and module/function complexity analysis
              │
              ▼
        Graph model (models.py)
              │
              ▼
        Exporters (exporters.py)
          ├── JSON schema v3
          ├── offline interactive HTML explorer
          └── Graphviz DOT dependency graph
```

## Scan pipeline

1. Resolve and validate the requested root directory.
2. Discover Python files while skipping known generated, hidden and environment directories.
3. Build directory and package nodes, including implicit namespace-package directories.
4. Derive dotted module names from relative paths.
5. Parse source text with `ast.parse`. No target module is imported or executed.
6. Collect class and function declarations and source line numbers.
7. Resolve statically visible absolute and relative imports against discovered module names.
8. Build the module dependency graph and find strongly connected components.
9. Calculate per-module line counts, estimated complexity, incoming/outgoing dependency counts and isolated modules.
10. Sort graph data for repeatable output and export it.

## Graph model

Node IDs use descriptive prefixes: `file:`, `directory:`, `package:`, `module:` and relative-path-qualified symbol IDs. Edges use `defines`, `contains` and `imports`. Import edges point from importer to imported module.

## HTML explorer

The HTML exporter embeds the graph payload directly into a single document. The report includes:

- Expandable directory/package/module/symbol hierarchy.
- Global search and node-kind filtering.
- A module-only dependency graph with pointer selection, zoom and pan.
- A details panel with source location, module metrics, imports and dependents.
- Summary cards and a module metrics table.
- A browser-side DOT download action.

No external JavaScript, CSS, font, API or server is required.

## Graphviz export

The DOT exporter emits a directed graph containing module nodes and internal import edges. It intentionally excludes directory and symbol containment edges so the result remains focused on module dependencies. Render with `dot -Tsvg dependencies.dot -o dependencies.svg`.

## Dependency cycles

Circular dependencies are detected with Tarjan's strongly connected components algorithm. A component with more than one module is reported as a cycle group. Self-imports are not included in the cycle list.

## Complexity metric

Module-level and function-level estimates start at 1 and add for common branch constructs (conditionals, loops, exception handlers and context managers), plus additional boolean operands. Function metrics exclude nested function and class bodies from the enclosing function score. It is intentionally lightweight and should not be interpreted as a full McCabe score for individual functions.

## Safety and scope

The scanner reads source files and parses syntax trees. It does not execute project code, install project dependencies, access the network or inspect Git history. Dynamic import behavior cannot be reliably inferred by static parsing and is not represented.
