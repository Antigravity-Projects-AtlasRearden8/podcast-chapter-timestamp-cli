# Status

## What Was Built
- `podcast_chapters/parser.py`: Plain-text chapter parser (`parse_chapters`, `parse_timestamp`, `format_timestamp`, `Chapter`) supporting leading/trailing timestamps, bracketed/dashed/colon formats, comments, duplicate/out-of-order validation, and `--sort`.
- `podcast_chapters/formatters.py`: Output formatters for `shownotes` (YouTube/Spotify/Apple Podcasts), `json` (Podcasting 2.0 `1.2.0`), `podlove` (Podlove Simple Chapters XML `1.2`), and `vtt` (WebVTT).
- `podcast_chapters/cli.py` & `podcast_chapters/__main__.py`: Zero-dependency `argparse` CLI supporting file or stdin input, `-f/--format`, `-o/--output`, `--sort`, `--force-hours`, `--separator`, and `--version`.
- `tests/test_podcast_chapters.py`: 12 unit and CLI integration tests.
- `README.md`, `LICENSE` (MIT, Copyright (c) 2026 Asdale Dynamics, LLC), `pyproject.toml`, and `idea.md`.

## How to Run
```bash
python3 -m podcast_chapters chapters.txt
python3 -m podcast_chapters chapters.txt -f json -o chapters.json
pytest -v
```

## Verification Results
- `pytest -v`: 12 passed in 0.03s.
- CLI smoke test (`python3 -m podcast_chapters -f shownotes` via stdin): exited 0 with expected `HH:MM:SS` output.

## Known Gaps
- Does not embed ID3/MP4 chapter atoms directly into audio files (intentionally scoped to text/JSON/XML/VTT chapter outputs).
