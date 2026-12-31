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
    analysis: dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> dict[str, Any]:
        kinds = ("file", "directory", "package", "module", "class", "function")
        counts = {kind: sum(node.kind == kind for node in self.nodes) for kind in kinds}
        return {
            "schema_version": 3,
            "root": self.root,
            "summary": {
                "files": counts["file"],
                "directories": counts["directory"],
                "packages": counts["package"],
                "modules": counts["module"],
                "classes": counts["class"],
                "functions": counts["function"],
                "internal_imports": sum(edge.kind == "imports" for edge in self.edges),
                "dependency_cycles": len(self.analysis.get("cycles", [])),
                "isolated_modules": len(self.analysis.get("isolated_modules", [])),
                "issues": len(self.issues),
            },
            "nodes": [asdict(node) for node in self.nodes],
            "edges": [asdict(edge) for edge in self.edges],
            "issues": [asdict(issue) for issue in self.issues],
            "analysis": self.analysis,
        }
