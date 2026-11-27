"""CLI entry point."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import check


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="append-only-csv",
        description="追記専用CSVの破損・重複・時系列の逆転を検出する",
    )
    parser.add_argument("csv_file", type=Path)
    parser.add_argument("--time-col", help="ISO 8601 の時刻列")
    parser.add_argument("--key-col", help="重複を許さないキー列")
    parser.add_argument("--json", action="store_true", help="JSONで出力")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    try:
        issues, rows = check(args.csv_file, args.time_col, args.key_col)
    except (OSError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2

    if args.json:
        payload = {"rows": rows, "issues": [i.__dict__ for i in issues]}
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(f"rows={rows} issues={len(issues)}")
        for i in issues:
            print(f"line {i.line} {i.kind} {i.detail}")
    return 1 if issues else 0


if __name__ == "__main__":
    raise SystemExit(main())
