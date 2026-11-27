# oncall-digest

Turns last week's pages into a short Markdown digest for the Monday ops sync, so nobody has to
scroll back through the alerts channel.

Reads an incident export (JSON or CSV) from whatever you page with, keeps the incidents opened in
the window, and prints open incidents first, then a table of everything else.

## Install

```sh
python -m venv .venv && . .venv/bin/activate
pip install -e .
```

No runtime dependencies; Python 3.10+.

## Usage

```sh
oncall-digest examples/incidents.json --until 2026-11-27 --team platform
oncall-digest export.csv --days 14 -o digest.md
```

Export format: a list of incidents (or `{"incidents": [...]}`) with `id`, `title`, `service`,
`severity` (`SEV1`..`SEV4`), `opened_at`, and optionally `acknowledged_at`, `resolved_at`,
`responder`, `tags`. Timestamps are ISO 8601; no offset means UTC. CSV uses the same column names,
with `tags` comma-separated.

## License

MIT
