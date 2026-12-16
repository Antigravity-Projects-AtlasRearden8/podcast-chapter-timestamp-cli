"""Parse and validate plain-text podcast chapter lists."""

from __future__ import annotations

import re
from dataclasses import dataclass

_TS_PATTERN = r"(?:\d{1,3}:)?\d{1,2}:\d{2}"
_LEADING_TS_RE = re.compile(
    rf"^\s*[\[\(]?({_TS_PATTERN})[\]\)]?\s*(?:[-–—:]\s+|\s+)(.+?)\s*$"
)
_TRAILING_TS_RE = re.compile(
    rf"^\s*(.+?)\s*(?:[-–—]\s+|\()\s*({_TS_PATTERN})\)?\s*$"
)


@dataclass(frozen=True)
class Chapter:
    """A single podcast chapter with a start time in seconds and a title."""

    start_seconds: int
    title: str


def parse_timestamp(ts: str) -> int:
    """Convert a MM:SS or HH:MM:SS timestamp string into total seconds."""
    parts = ts.strip().split(":")
    if len(parts) == 2:
        hours = 0
        minutes_str, seconds_str = parts
    elif len(parts) == 3:
        hours_str, minutes_str, seconds_str = parts
        if not hours_str.isdigit():
            raise ValueError(f"Invalid hours in timestamp: {ts!r}")
        hours = int(hours_str)
    else:
        raise ValueError(f"Invalid timestamp format: {ts!r}")

    if not (minutes_str.isdigit() and seconds_str.isdigit()):
        raise ValueError(f"Invalid timestamp digits: {ts!r}")

    minutes = int(minutes_str)
    seconds = int(seconds_str)
    if minutes >= 60 or seconds >= 60:
        raise ValueError(f"Minutes and seconds must be < 60 in timestamp: {ts!r}")

    return hours * 3600 + minutes * 60 + seconds


def format_timestamp(seconds: int, force_hours: bool = False) -> str:
    """Format total seconds as MM:SS or HH:MM:SS."""
    if seconds < 0:
        raise ValueError(f"Timestamp seconds cannot be negative: {seconds}")
    hours, rem = divmod(seconds, 3600)
    minutes, secs = divmod(rem, 60)
    if hours > 0 or force_hours:
        return f"{hours:02d}:{minutes:02d}:{secs:02d}"
    return f"{minutes:02d}:{secs:02d}"


def parse_chapters(text: str, sort: bool = False) -> list[Chapter]:
    """Parse plain-text lines into a validated list of Chapter objects.

    Blank lines and lines starting with '#' are ignored.
    """
    chapters: list[Chapter] = []
    for line_no, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue

        match = _LEADING_TS_RE.match(line)
        if match:
            ts_str, title = match.group(1), match.group(2).strip()
        else:
            trailing = _TRAILING_TS_RE.match(line)
            if not trailing:
                raise ValueError(
                    f"Line {line_no}: could not parse timestamp and title from {raw_line!r}"
                )
            title, ts_str = trailing.group(1).strip(), trailing.group(2)

        if not title:
            raise ValueError(f"Line {line_no}: chapter title cannot be empty")

        start_seconds = parse_timestamp(ts_str)
        chapters.append(Chapter(start_seconds=start_seconds, title=title))

    if not chapters:
        raise ValueError("No chapters found in input.")

    if sort:
        chapters.sort(key=lambda c: c.start_seconds)

    seen: set[int] = set()
    prev = -1
    for ch in chapters:
        if ch.start_seconds in seen:
            raise ValueError(
                f"Duplicate timestamp at {format_timestamp(ch.start_seconds)} ({ch.title!r})"
            )
        if ch.start_seconds < prev:
            raise ValueError(
                f"Out-of-order timestamp at {format_timestamp(ch.start_seconds)} "
                f"({ch.title!r}); pass --sort to sort automatically"
            )
        seen.add(ch.start_seconds)
        prev = ch.start_seconds

    return chapters
