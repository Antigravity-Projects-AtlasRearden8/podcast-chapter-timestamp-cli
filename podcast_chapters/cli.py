"""Command-line interface for podcast-chapters."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from podcast_chapters import __version__
from podcast_chapters.formatters import (
    format_json,
    format_podlove,
    format_shownotes,
    format_vtt,
)
from podcast_chapters.parser import parse_chapters


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="podcast-chapters",
        description="Convert plain-text chapter timestamps into podcast player formats.",
    )
    parser.add_argument(
        "input",
        nargs="?",
        default="-",
        help="Path to plain-text chapters file (default: read from stdin).",
    )
    parser.add_argument(
        "-f",
        "--format",
        choices=["shownotes", "json", "podlove", "vtt"],
        default="shownotes",
        help="Output format (default: shownotes).",
    )
    parser.add_argument(
        "-o",
        "--output",
        default="-",
        help="Output file path (default: write to stdout).",
    )
    parser.add_argument(
        "--sort",
        action="store_true",
        help="Sort chapters by timestamp instead of failing on out-of-order lines.",
    )
    parser.add_argument(
        "--force-hours",
        action="store_true",
        help="Always use HH:MM:SS in shownotes output.",
    )
    parser.add_argument(
        "--separator",
        default=" ",
        help="Separator between timestamp and title in shownotes (default: ' ').",
    )
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.input == "-":
        raw_text = sys.stdin.read()
    else:
        input_path = Path(args.input)
        if not input_path.is_file():
            print(f"Error: input file not found: {args.input}", file=sys.stderr)
            return 1
        raw_text = input_path.read_text(encoding="utf-8")

    try:
        chapters = parse_chapters(raw_text, sort=args.sort)
    except ValueError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1

    if args.format == "shownotes":
        rendered = format_shownotes(
            chapters, force_hours=args.force_hours, separator=args.separator
        )
    elif args.format == "json":
        rendered = format_json(chapters)
    elif args.format == "podlove":
        rendered = format_podlove(chapters)
    else:
        rendered = format_vtt(chapters)

    if args.output == "-":
        sys.stdout.write(rendered)
    else:
        Path(args.output).write_text(rendered, encoding="utf-8")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
