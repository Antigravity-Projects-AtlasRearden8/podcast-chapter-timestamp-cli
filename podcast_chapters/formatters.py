"""Format parsed chapters into common podcast player formats."""

from __future__ import annotations

import json
from xml.sax.saxutils import escape

from podcast_chapters.parser import Chapter, format_timestamp


def format_shownotes(
    chapters: list[Chapter],
    force_hours: bool = False,
    separator: str = " ",
) -> str:
    """Format chapters for YouTube, Spotify, and Apple Podcasts show notes."""
    use_hours = force_hours or any(c.start_seconds >= 3600 for c in chapters)
    lines = [
        f"{format_timestamp(c.start_seconds, force_hours=use_hours)}{separator}{c.title}"
        for c in chapters
    ]
    return "\n".join(lines) + "\n"


def format_json(chapters: list[Chapter], indent: int = 2) -> str:
    """Format chapters as Podcasting 2.0 JSON (version 1.2.0)."""
    payload = {
        "version": "1.2.0",
        "chapters": [
            {"startTime": c.start_seconds, "title": c.title} for c in chapters
        ],
    }
    return json.dumps(payload, indent=indent, ensure_ascii=False) + "\n"


def format_podlove(chapters: list[Chapter]) -> str:
    """Format chapters as Podlove Simple Chapters XML (version 1.2)."""
    lines = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<psc:chapters version="1.2" xmlns:psc="http://podlove.org/simple-chapters">',
    ]
    for c in chapters:
        ts = format_timestamp(c.start_seconds, force_hours=True) + ".000"
        lines.append(f'  <psc:chapter start="{ts}" title="{escape(c.title, {"\"": "&quot;"})}" />')
    lines.append("</psc:chapters>")
    return "\n".join(lines) + "\n"


def format_vtt(chapters: list[Chapter], default_duration: int = 60) -> str:
    """Format chapters as WebVTT."""
    lines = ["WEBVTT", ""]
    for idx, c in enumerate(chapters):
        start = format_timestamp(c.start_seconds, force_hours=True) + ".000"
        if idx + 1 < len(chapters):
            end_secs = chapters[idx + 1].start_seconds
        else:
            end_secs = c.start_seconds + default_duration
        end = format_timestamp(end_secs, force_hours=True) + ".000"
        lines.append(f"{start} --> {end}")
        lines.append(c.title)
        lines.append("")
    return "\n".join(lines)
