import argparse
import sys
from collections.abc import Sequence
from pathlib import Path

from goedl.delete import delete_files
from goedl.ingest import ingest_files
from goedl.list_files import list_files
from goedl.stage import stage_files


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="goedl",
        description="GOEDL data catalog with subcommands: ingest, list, stage, delete",
    )
    subparsers = parser.add_subparsers(dest="command")
    parser_ingest = subparsers.add_parser("ingest", help="Ingest a path into the data lake")
    parser_ingest.add_argument("-p", "--path", type=Path, default=Path("."), help="Path to ingest")
    parser_ingest.set_defaults(func=lambda args: ingest_files(args.path))
    parser_list = subparsers.add_parser("list", help="List files matching a query")
    parser_list.add_argument("query", type=str, help="Query in the GOEDL query language")
    parser_list.add_argument("-s", "--size", type=int, default=None, help="Maximum number of results to return")
    parser_list.set_defaults(func=lambda args: list_files(args.query, args.size))
    parser_stage = subparsers.add_parser("stage", help="Stage files matching a query")
    parser_stage.add_argument("query", type=str, help="Query in the GOEDL query language")
    parser_stage.add_argument("-t", "--target", type=Path, default=Path("."), help="Path to stage the files into")
    parser_stage.set_defaults(func=lambda args: stage_files(args.query, args.target))
    parser_delete = subparsers.add_parser("delete", help="Delete files matching a query")
    parser_delete.add_argument("query", type=str, help="Query in the GOEDL query language")
    parser_delete.add_argument("-y", "--yes", action="store_true", help="Do not ask for confirmation")
    parser_delete.set_defaults(func=lambda args: delete_files(args.query, args.yes))
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    if not hasattr(args, "func"):
        parser.print_usage()
        return 1
    try:
        args.func(args)
    except Exception as e:
        print(str(e), file=sys.stderr)
        return 1
    return 0
