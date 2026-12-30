"""Typed data structures used by the scanner and exporters."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any


@dataclass(slots=True)
class Node:
    id: str
    kind: str
    label: str
    path: str
    line: int | None = None
    qualified_name: str | None = None


@dataclass(slots=True)
class Edge:
    source: str
    target: str
    kind: str


@dataclass(slots=True)
class Issue:
    path: str
    message: str
    line: int | None = None


@dataclass(slots=True)
class Graph:
    root: str
    nodes: list[Node] = field(default_factory=list)
    edges: list[Edge] = field(default_factory=list)
    issues: list[Issue] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        counts = {kind: sum(node.kind == kind for node in self.nodes) for kind in
                  ("file", "module", "class", "function")}
        return {
            "schema_version": 1,
            "root": self.root,
            "summary": {
                "files": counts["file"],
                "modules": counts["module"],
                "classes": counts["class"],
                "functions": counts["function"],
                "internal_imports": sum(edge.kind == "imports" for edge in self.edges),
                "issues": len(self.issues),
            },
            "nodes": [asdict(node) for node in self.nodes],
            "edges": [asdict(edge) for edge in self.edges],
            "issues": [asdict(issue) for issue in self.issues],
        }
