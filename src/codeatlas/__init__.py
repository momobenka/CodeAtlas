"""CodeAtlas: static architecture maps for Python repositories."""

from codeatlas.rules import evaluate_boundary_rules
from codeatlas.scanner import scan_repository

__version__ = "1.0.0"

__all__ = ["__version__", "evaluate_boundary_rules", "scan_repository"]
