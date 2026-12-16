# Podcast Chapter Timestamp CLI

A zero-dependency Python CLI that turns plain-text chapter notes into clean, validated chapter formats for YouTube, Spotify, Apple Podcasts, Podcasting 2.0 JSON, Podlove Simple Chapters XML, and WebVTT.

Built by **Asdale Dynamics, LLC**.

## Features

- Parses messy plain-text chapter notes (`0:00 Intro`, `[02:15] Guest`, `05:30 - Topic`, `Wrap Up (15:45)`).
- Validates timestamps (catches invalid minutes/seconds, duplicates, and out-of-order entries).
- Optional `--sort` flag to automatically sort out-of-order timestamps.
- Outputs:
  - `shownotes` (default): `MM:SS` or `HH:MM:SS` for YouTube, Spotify, and Apple Podcasts.
  - `json`: Podcasting 2.0 JSON chapters (`version: "1.2.0"`).
  - `podlove`: Podlove Simple Chapters XML (`version="1.2"`).
  - `vtt`: WebVTT chapter cues.

## Installation

Requires Python 3.10+. No external dependencies.

```bash
pip install -e .
```

Or run directly without installing:

```bash
python3 -m podcast_chapters --help
```

## Usage

Create a plain-text file `chapters.txt`:

```text
0:00 Intro
4:5 Guest Q&A
12:30 - Deep Dive
1:02:03 Wrap Up
```

Convert to YouTube/Spotify show notes:

```bash
python3 -m podcast_chapters chapters.txt
```

Convert to Podcasting 2.0 JSON:

```bash
python3 -m podcast_chapters chapters.txt -f json -o chapters.json
```

Convert to Podlove Simple Chapters XML:

```bash
python3 -m podcast_chapters chapters.txt -f podlove -o chapters.psc.xml
```

Convert to WebVTT:

```bash
python3 -m podcast_chapters chapters.txt -f vtt -o chapters.vtt
```

Read from stdin and sort out-of-order lines:

```bash
printf "10:00 Second\n0:00 First\n" | python3 -m podcast_chapters --sort
```

## Running Tests

```bash
pytest
```

## License

MIT License — see [LICENSE](LICENSE). Copyright (c) 2026 Asdale Dynamics, LLC.
