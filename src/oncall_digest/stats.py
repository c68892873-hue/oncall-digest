"""Response-time stats for the digest."""

from __future__ import annotations

from collections import Counter
from datetime import timedelta
from statistics import median
from typing import Optional

from .models import Incident


def _fmt(td: Optional[timedelta]) -> str:
    if td is None:
        return "-"
    mins = int(td.total_seconds() // 60)
    return f"{mins // 60}h {mins % 60:02d}m" if mins >= 60 else f"{mins}m"


def mtta(incidents: list[Incident]) -> Optional[timedelta]:
    acks = [i.time_to_ack for i in incidents if i.time_to_ack is not None]
    return timedelta(seconds=median(a.total_seconds() for a in acks)) if acks else None


def mttr(incidents: list[Incident]) -> Optional[timedelta]:
    res = [i.time_to_resolve for i in incidents if i.time_to_resolve is not None]
    return timedelta(seconds=median(r.total_seconds() for r in res)) if res else None


def noisiest(incidents: list[Incident], n: int = 3) -> list[tuple[str, int]]:
    return Counter(i.service for i in incidents).most_common(n)


def by_severity(incidents: list[Incident]) -> dict[str, int]:
    c = Counter(i.severity for i in incidents)
    return dict(sorted(c.items()))


def render_stats(incidents: list[Incident]) -> str:
    if not incidents:
        return ""
    sev = ", ".join(f"{k}: {v}" for k, v in by_severity(incidents).items())
    top = ", ".join(f"{s} ({n})" for s, n in noisiest(incidents))
    return (
        "## Numbers\n\n"
        f"- Median time to acknowledge: {_fmt(mtta(incidents))}\n"
        f"- Median time to resolve: {_fmt(mttr(incidents))}\n"
        f"- By severity: {sev}\n"
        f"- Noisiest services: {top}\n\n"
    )
