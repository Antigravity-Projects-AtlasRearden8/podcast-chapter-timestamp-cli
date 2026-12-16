"""Tests for podcast_chapters parser, formatters, and CLI."""

from __future__ import annotations

import json
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from podcast_chapters.cli import main
from podcast_chapters.formatters import (
    format_json,
    format_podlove,
    format_shownotes,
    format_vtt,
)
from podcast_chapters.parser import (
    Chapter,
    format_timestamp,
    parse_chapters,
    parse_timestamp,
)


def test_parse_timestamp_valid() -> None:
    assert parse_timestamp("0:00") == 0
    assert parse_timestamp("4:05") == 245
    assert parse_timestamp("12:34") == 754
    assert parse_timestamp("1:02:03") == 3723
    assert parse_timestamp("10:00:00") == 36000


def test_parse_timestamp_invalid() -> None:
    with pytest.raises(ValueError):
        parse_timestamp("12:60")
    with pytest.raises(ValueError):
        parse_timestamp("60:00")
    with pytest.raises(ValueError):
        parse_timestamp("abc")
    with pytest.raises(ValueError):
        parse_timestamp("1:2:3:4")


def test_format_timestamp() -> None:
    assert format_timestamp(0) == "00:00"
    assert format_timestamp(65) == "01:05"
    assert format_timestamp(3661) == "01:01:01"
    assert format_timestamp(65, force_hours=True) == "00:01:05"
    with pytest.raises(ValueError):
        format_timestamp(-1)


def test_parse_chapters_various_styles() -> None:
    raw = """
    # Episode 42 chapters

    0:00 Intro
    [02:15] Guest Background
    05:30 - Main Topic
    10:00: Deep Dive
    Wrap Up (15:45)
    Bonus Q&A - 1:02:03
    """
    chapters = parse_chapters(raw)
    assert chapters == [
        Chapter(0, "Intro"),
        Chapter(135, "Guest Background"),
        Chapter(330, "Main Topic"),
        Chapter(600, "Deep Dive"),
        Chapter(945, "Wrap Up"),
        Chapter(3723, "Bonus Q&A"),
    ]


def test_parse_chapters_out_of_order_and_sort() -> None:
    raw = "10:00 Second\n0:00 First\n"
    with pytest.raises(ValueError, match="Out-of-order"):
        parse_chapters(raw)

    sorted_chapters = parse_chapters(raw, sort=True)
    assert [c.title for c in sorted_chapters] == ["First", "Second"]


def test_parse_chapters_duplicate_and_empty() -> None:
    with pytest.raises(ValueError, match="Duplicate"):
        parse_chapters("0:00 A\n00:00 B\n")
    with pytest.raises(ValueError, match="No chapters"):
        parse_chapters("\n# just a comment\n")


def test_format_shownotes() -> None:
    chapters = [Chapter(0, "Intro"), Chapter(3665, "Hour Mark")]
    out = format_shownotes(chapters)
    assert out == "00:00:00 Intro\n01:01:05 Hour Mark\n"

    short = [Chapter(0, "Intro"), Chapter(90, "Next")]
    assert format_shownotes(short, separator=" - ") == "00:00 - Intro\n01:30 - Next\n"


def test_format_json() -> None:
    chapters = [Chapter(0, "Intro"), Chapter(125, "Topic")]
    data = json.loads(format_json(chapters))
    assert data["version"] == "1.2.0"
    assert data["chapters"] == [
        {"startTime": 0, "title": "Intro"},
        {"startTime": 125, "title": "Topic"},
    ]


def test_format_podlove_escapes_xml() -> None:
    chapters = [Chapter(0, 'Q&A: "AI" <2026>')]
    xml_str = format_podlove(chapters)
    root = ET.fromstring(xml_str)
    child = root[0]
    assert child.attrib["start"] == "00:00:00.000"
    assert child.attrib["title"] == 'Q&A: "AI" <2026>'


def test_format_vtt() -> None:
    chapters = [Chapter(0, "Intro"), Chapter(120, "Outro")]
    vtt = format_vtt(chapters, default_duration=30)
    assert vtt.startswith("WEBVTT\n\n")
    assert "00:00:00.000 --> 00:02:00.000\nIntro\n" in vtt
    assert "00:02:00.000 --> 00:02:30.000\nOutro\n" in vtt


def test_cli_file_and_output(tmp_path: Path) -> None:
    in_file = tmp_path / "notes.txt"
    out_file = tmp_path / "chapters.json"
    in_file.write_text("0:00 Intro\n5:00 Main\n", encoding="utf-8")

    rc = main([str(in_file), "-f", "json", "-o", str(out_file)])
    assert rc == 0
    data = json.loads(out_file.read_text(encoding="utf-8"))
    assert len(data["chapters"]) == 2


def test_cli_missing_file(capsys: pytest.CaptureFixture[str]) -> None:
    rc = main(["/nonexistent/path/chapters.txt"])
    assert rc == 1
    assert "not found" in capsys.readouterr().err
