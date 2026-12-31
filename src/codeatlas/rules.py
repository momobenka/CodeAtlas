"""Configurable architectural dependency boundary checks."""
from __future__ import annotations

import fnmatch
from typing import Any

from codeatlas.models import Graph


def evaluate_boundary_rules(
    graph: Graph, rules: list[dict[str, Any]]
) -> list[dict[str, str]]:
    """Return import edges that violate configured module boundary rules.

    Each rule requires a name, a source glob, and one or more forbidden target globs.
    Matching is case-sensitive and uses dotted module names.
    """
    modules = {node.id: node for node in graph.nodes if node.kind == "module"}
    normalized: list[tuple[str, str, tuple[str, ...]]] = []
    for index, rule in enumerate(rules):
        if not isinstance(rule, dict):
            raise ValueError(f"Boundary rule {index + 1} must be an object.")
        name = rule.get("name")
        source = rule.get("source")
        targets = rule.get("forbidden_targets")
        if not isinstance(name, str) or not name.strip():
            raise ValueError(f"Boundary rule {index + 1} requires a non-empty name.")
        if not isinstance(source, str) or not source.strip():
            raise ValueError(f"Boundary rule '{name}' requires a source glob.")
        if (
            not isinstance(targets, list)
            or not targets
            or any(not isinstance(item, str) or not item.strip() for item in targets)
        ):
            raise ValueError(
                f"Boundary rule '{name}' requires a non-empty forbidden_targets list."
            )
        normalized.append((name, source, tuple(targets)))

    violations: list[dict[str, str]] = []
    for edge in graph.edges:
        if edge.kind != "imports":
            continue
        source_node = modules.get(edge.source)
        target_node = modules.get(edge.target)
        if source_node is None or target_node is None:
            continue
        source_name = source_node.qualified_name or source_node.label
        target_name = target_node.qualified_name or target_node.label
        for name, source_pattern, target_patterns in normalized:
            if fnmatch.fnmatchcase(source_name, source_pattern) and any(
                fnmatch.fnmatchcase(target_name, pattern) for pattern in target_patterns
            ):
                violations.append({
                    "rule": name,
                    "source": source_name,
                    "source_path": source_node.path,
                    "target": target_name,
                    "target_path": target_node.path,
                })
    return sorted(
        violations,
        key=lambda item: (item["rule"], item["source"], item["target"], item["source_path"]),
    )
