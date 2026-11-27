"""oncall-digest: turn last week's pages into something people will read."""

from __future__ import annotations

import argparse
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .load import LoadError, in_window, load_incidents
from .render import render_markdown


def _week_window(end: datetime | None, days: int) -> tuple[datetime, datetime]:
    end = end or datetime.now(timezone.utc).replace(hour=0, minute=0, second=0, microsecond=0)
    return end - timedelta(days=days), end


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="oncall-digest", description=__doc__)
    p.add_argument("export", type=Path, help="incident export (.json or .csv)")
    p.add_argument("--team", default="platform", help="team name for the heading")
    p.add_argument("--days", type=int, default=7, help="window length in days (default 7)")
    p.add_argument("--until", help="end of window, ISO date (default: today 00:00 UTC)")
    p.add_argument("-o", "--output", type=Path, help="write Markdown here instead of stdout")
    return p


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    until = None
    if args.until:
        until = datetime.fromisoformat(args.until).replace(tzinfo=timezone.utc)
    start, end = _week_window(until, args.days)

    try:
        incidents = in_window(load_incidents(args.export), start, end)
    except LoadError as exc:
        print(f"oncall-digest: {exc}", file=sys.stderr)
        return 2

    md = render_markdown(incidents, start, end, args.team)
    if args.output:
        args.output.write_text(md)
    else:
        sys.stdout.write(md)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
