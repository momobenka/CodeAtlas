# Architectural boundary rules

Boundary rules detect internal imports that cross a forbidden module boundary. They are evaluated statically against resolved internal import edges; they do not execute project code.

## Rule file

Create a JSON file such as boundary-rules.json:

```json
{
  "rules": [
    {
      "name": "Domain must not depend on infrastructure",
      "source": "myapp.domain.*",
      "forbidden_targets": [
        "myapp.infrastructure.*"
      ]
    },
    {
      "name": "Application must not depend on UI",
      "source": "myapp.application.*",
      "forbidden_targets": [
        "myapp.ui.*",
        "myapp.web.*"
      ]
    }
  ]
}
```

Each rule requires:
- name: human-readable rule identifier.
- source: case-sensitive glob matching importing module names.
- forbidden_targets: one or more case-sensitive globs matching imported module names.

Patterns match dotted Python module names. A violation is reported for each resolved import edge that matches both the source pattern and any forbidden target pattern.

## CLI

```bash
codeatlas scan . --rules boundary-rules.json --html report.html --json graph.json
```

To make boundary violations fail a CI command:

```bash
codeatlas scan . --rules boundary-rules.json --fail-on-violations
```

The report and JSON export include the boundary_violations array. Exit code 1 is returned when --fail-on-violations is set and at least one violation is found. Invalid rule files return an error.

## Limitations

Rules only evaluate imports CodeAtlas resolves confidently. Dynamic imports, runtime dependency injection and external package imports are outside this check. Boundary rules are an architectural guardrail, not a complete dependency-policy or security system.
