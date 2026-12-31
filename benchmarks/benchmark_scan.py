"""Small reproducible benchmark for CodeAtlas scanner throughput.

Run with: python benchmarks/benchmark_scan.py --modules 1000
"""
from __future__ import annotations

import argparse
import tempfile
import time
import tracemalloc
from pathlib import Path

from codeatlas import scan_repository


def build_project(root: Path, module_count: int) -> None:
    for index in range(module_count):
        next_module = (index + 1) % module_count
        source = (
            f"import module_{next_module}\n"
            f"VALUE_{index} = {index}\n"
            "def calculate(value):\n"
            "    if value > 0 and value % 2 == 0:\n"
            "        return value * 2\n"
            "    return value\n"
        )
        (root / f"module_{index}.py").write_text(source, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Benchmark CodeAtlas on a synthetic Python project."
    )
    parser.add_argument("--modules", type=int, default=1000)
    args = parser.parse_args()
    if args.modules < 1:
        parser.error("--modules must be greater than zero")

    with tempfile.TemporaryDirectory(prefix="codeatlas-benchmark-") as directory:
        root = Path(directory)
        build_project(root, args.modules)
        tracemalloc.start()
        started = time.perf_counter()
        graph = scan_repository(root)
        elapsed = time.perf_counter() - started
        _, peak_bytes = tracemalloc.get_traced_memory()
        tracemalloc.stop()

    summary = graph.to_dict()["summary"]
    print(f"Modules: {summary['modules']}")
    print(f"Files: {summary['files']}")
    print(f"Import edges: {summary['internal_imports']}")
    print(f"Cycles: {summary['dependency_cycles']}")
    print(f"Elapsed: {elapsed:.3f}s")
    print(f"Peak traced memory: {peak_bytes / (1024 * 1024):.1f} MiB")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
