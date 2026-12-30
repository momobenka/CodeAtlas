# Architecture

CodeAtlas 0.1.0 is intentionally small and split into four layers.

```text
CLI (cli.py)
  └── Scanner (scanner.py) ──> Graph model (models.py)
                                  │
                                  └── Exporters (exporters.py)
                                        ├── JSON
                                        └── self-contained HTML
```

## Scan pipeline

1. Resolve the requested root directory.
2. Discover `.py` files while skipping known generated, hidden and environment directories.
3. Derive a dotted module name from each relative path.
4. Parse source text with `ast.parse`. No target module is imported or executed.
5. Collect class and function declarations and their source line numbers.
6. Resolve statically visible imports against discovered module names.
7. Sort graph data for repeatable output and export it.

## Graph model

Nodes have stable, descriptive IDs:
- `file:<relative-path>`
- `module:<dotted-module>`
- `<relative-path>::<qualified-symbol>`

Edges use `defines`, `contains` and `imports`. The `imports` edge direction is importer → imported module.

## Safety and scope

The scanner reads source files and parses syntax trees. It does not execute project code, install project dependencies, access the network or inspect Git history. Dynamic import behavior cannot be reliably inferred by static parsing and is not represented.
