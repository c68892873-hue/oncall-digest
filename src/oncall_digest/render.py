"""Render a digest as Markdown."""

from __future__ import annotations

from datetime import datetime

from .models import Incident
from .stats import render_stats


def _fmt_ts(ts: datetime) -> str:
    return ts.strftime("%a %d %b %H:%M UTC")


def render_markdown(incidents: list[Incident], start: datetime, end: datetime, team: str) -> str:
    lines = [
        f"# On-call digest: {team}",
        "",
        f"{start:%d %b} to {end:%d %b %Y}. {len(incidents)} incidents.",
        "",
    ]
    if not incidents:
        lines.append("Quiet week. Nothing paged.")
        return "\n".join(lines) + "\n"

    open_ones = [i for i in incidents if not i.is_resolved]
    if open_ones:
        lines += ["## Still open", ""]
        for i in sorted(open_ones, key=lambda i: i.severity_rank()):
            lines.append(f"- **{i.severity}** {i.service}: {i.title} (opened {_fmt_ts(i.opened_at)})")
        lines.append("")

    lines.append(render_stats(incidents).rstrip("\n"))
    lines.append("")
    lines += ["## Incidents", "", "| Opened | Sev | Service | Title | Responder |", "|---|---|---|---|---|"]
    for i in incidents:
        lines.append(
            f"| {_fmt_ts(i.opened_at)} | {i.severity} | {i.service} | {i.title} | {i.responder or '-'} |"
        )
    return "\n".join(lines) + "\n"
