"""Command-line interface."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from codeatlas import __version__
from codeatlas.exporters import write_dot, write_html, write_json
from codeatlas.rules import evaluate_boundary_rules
from codeatlas.scanner import scan_repository


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="codeatlas",
        description="Map Python source files, symbols and internal imports.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    commands = parser.add_subparsers(dest="command", required=True)
    scan = commands.add_parser("scan", help="scan a repository and export its architecture map")
    scan.add_argument("path", type=Path, help="repository directory to scan")
    scan.add_argument(
        "--html",
        type=Path,
        default=Path("codeatlas-report.html"),
        help="HTML report destination (default: codeatlas-report.html)",
    )
    scan.add_argument("--json", type=Path, default=None, help="optional JSON graph destination")
    scan.add_argument("--dot", type=Path, default=None, help="optional Graphviz DOT destination")
    scan.add_argument(
        "--exclude",
        action="append",
        default=[],
        metavar="PATTERN",
        help="additional relative-path glob to exclude; may be repeated",
    )
    scan.add_argument(
        "--rules",
        type=Path,
        default=None,
        help="JSON file containing architectural import boundary rules",
    )
    scan.add_argument(
        "--fail-on-violations",
        action="store_true",
        help="return exit code 1 when architectural boundary rules are violated",
    )
    scan.add_argument(
        "--fail-on-issues",
        action="store_true",
        help="return exit code 1 when source files cannot be analyzed",
    )
    scan.add_argument(
        "--max-file-size",
        type=int,
        default=1_000_000,
        help="skip files larger than this many bytes (default: 1000000)",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.max_file_size < 1:
        parser.error("--max-file-size must be greater than zero")
    if args.fail_on_violations and args.rules is None:
        parser.error("--fail-on-violations requires --rules")
    try:
        graph = scan_repository(args.path, tuple(args.exclude), args.max_file_size)
        if args.rules:
            rule_document = json.loads(args.rules.read_text(encoding="utf-8"))
            if not isinstance(rule_document, dict) or not isinstance(
                rule_document.get("rules"), list
            ):
                raise ValueError("Boundary rules file must contain a top-level 'rules' list.")
            graph.analysis["boundary_violations"] = evaluate_boundary_rules(
                graph, rule_document["rules"]
            )
        else:
            graph.analysis["boundary_violations"] = []
        write_html(graph, args.html)
        if args.json:
            write_json(graph, args.json)
        if args.dot:
            write_dot(graph, args.dot)
    except (OSError, ValueError) as exc:
        print(f"codeatlas: error: {exc}", file=sys.stderr)
        return 2

    summary = graph.to_dict()["summary"]
    print(f"Analyzed {summary['files']} Python files.")
    print(
        f"Found {summary['modules']} modules, {summary['classes']} classes, "
        f"{summary['functions']} functions and {summary['internal_imports']} internal imports."
    )
    print(
        f"Dependency cycles: {summary['dependency_cycles']} · "
        f"Isolated modules: {summary['isolated_modules']}"
    )
    if summary["issues"]:
        print(f"Encountered {summary['issues']} parse/read issue(s).", file=sys.stderr)
        for issue in graph.issues[:20]:
            location = f":{issue.line}" if issue.line else ""
            print(
                f"  {issue.path}{location}: {issue.message}",
                file=sys.stderr,
            )
        if len(graph.issues) > 20:
            print(f"  ... and {len(graph.issues) - 20} more issue(s).", file=sys.stderr)
    violations = graph.analysis.get("boundary_violations", [])
    print(f"Architecture boundary violations: {len(violations)}")
    for violation in violations:
        print(
            f"  {violation['rule']}: {violation['source']} -> {violation['target']}",
            file=sys.stderr,
        )
    print(f"HTML report: {args.html}")
    if args.json:
        print(f"JSON graph:  {args.json}")
    if args.dot:
        print(f"DOT graph:   {args.dot}")
    if args.fail_on_issues and summary["issues"]:
        return 1
    if args.fail_on_violations and graph.analysis.get("boundary_violations"):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
