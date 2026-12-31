# Python API

CodeAtlas exposes a small public API from the package root.

## Scan a repository

```python
from codeatlas import scan_repository

graph = scan_repository(
    "path/to/project",
    exclude=("*/generated/*",),
    max_file_size=1_000_000,
)

payload = graph.to_dict()
print(payload["summary"])
print(payload["analysis"]["cycles"])
```

The scanner reads Python source and parses it with ast. It does not import or execute the scanned project.

## Evaluate architecture boundaries

```python
from codeatlas import evaluate_boundary_rules, scan_repository

graph = scan_repository("path/to/project")
violations = evaluate_boundary_rules(graph, [
    {
        "name": "Domain must not depend on infrastructure",
        "source": "myapp.domain.*",
        "forbidden_targets": ["myapp.infrastructure.*"],
    }
])

for violation in violations:
    print(violation)
```

The evaluator returns a deterministically sorted list of dictionaries. Each violation contains the rule name, source and target module names, and their relative source paths.

## Compatibility

The public entry points are scan_repository and evaluate_boundary_rules. The graph payload is versioned independently through schema_version; consumers should check the version before reading analysis fields. CodeAtlas 1.0.0 defines these entry points and schema v3 as the stable API surface. Breaking changes to either require a new major version.
