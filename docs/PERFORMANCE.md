# Performance validation

Run a reproducible synthetic scan from the repository root:

```bash
python benchmarks/benchmark_scan.py --modules 1000
```

The benchmark creates a temporary project with a configurable number of Python modules, cyclic imports, and representative functions. It reports elapsed scan time and peak traced Python memory. It does not impose a machine-specific pass/fail threshold; compare results on the same machine and Python version.

The test suite also includes a deep strongly connected component case and a self-scan integration test to catch recursion and deterministic-output regressions.
