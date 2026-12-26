from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .core import _parse_size, find_duplicates


def _human_size(size: int) -> str:
    if size < 1024:
        return f"{size} B"
    for suffix in ("KB", "MB", "GB", "TB"):
        size /= 1024
        if size < 1024:
            return f"{size:.1f} {suffix}"
    return f"{size:.1f} TB"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="dupesweep",
        description="Find duplicate files without deleting or modifying anything.",
    )
    parser.add_argument("paths", nargs="+", type=Path, help="Files or directories to scan")
    parser.add_argument("--min-size", default="1", help="Minimum file size (for example: 1MB)")
    parser.add_argument("--exclude", nargs="*", default=[], help="File or directory names to skip")
    parser.add_argument("--json", action="store_true", help="Output machine-readable JSON")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        groups = find_duplicates(
            args.paths,
            min_size=_parse_size(args.min_size),
            excluded_names=args.exclude,
        )
    except (ValueError, FileNotFoundError) as exc:
        parser.error(str(exc))

    if args.json:
        print(json.dumps([
            {
                "size": group.size,
                "sha256": group.digest,
                "paths": [str(path) for path in group.paths],
            }
            for group in groups
        ], indent=2))
    else:
        if not groups:
            print("No duplicate files found.")
        for group in groups:
            print(f"\n{_human_size(group.size)}  {group.digest}")
            for path in group.paths:
                print(f"  {path}")

    return 1 if groups else 0


if __name__ == "__main__":
    sys.exit(main())
