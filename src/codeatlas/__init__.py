"""CodeAtlas: static architecture maps for Python repositories."""

__version__ = "0.9.0rc1"

from codeatlas.rules import evaluate_boundary_rules
from codeatlas.scanner import scan_repository

__all__ = ["__version__", "evaluate_boundary_rules", "scan_repository"]
