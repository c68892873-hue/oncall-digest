"""Load incidents from a JSON or CSV export."""

from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable, Optional

from .models import Incident


class LoadError(ValueError):
    pass


def _parse_ts(value: Optional[str]) -> Optional[datetime]:
    if value in (None, ""):
        return None
    value = value.strip().replace("Z", "+00:00")
    try:
        ts = datetime.fromisoformat(value)
    except ValueError as exc:
        raise LoadError(f"bad timestamp: {value!r}") from exc
    if ts.tzinfo is None:
        ts = ts.replace(tzinfo=timezone.utc)
    return ts


def _from_record(rec: dict) -> Incident:
    missing = [k for k in ("id", "title", "service", "severity", "opened_at") if not rec.get(k)]
    if missing:
        raise LoadError(f"incident {rec.get('id', '?')}: missing {', '.join(missing)}")
    tags = rec.get("tags") or []
    if isinstance(tags, str):
        tags = [t.strip() for t in tags.split(",") if t.strip()]
    return Incident(
        id=str(rec["id"]),
        title=rec["title"].strip(),
        service=rec["service"].strip(),
        severity=rec["severity"].strip().upper(),
        opened_at=_parse_ts(rec["opened_at"]),
        acknowledged_at=_parse_ts(rec.get("acknowledged_at")),
        resolved_at=_parse_ts(rec.get("resolved_at")),
        responder=(rec.get("responder") or None),
        tags=list(tags),
    )


def load_incidents(path: Path) -> list[Incident]:
    path = Path(path)
    if not path.exists():
        raise LoadError(f"{path}: no such file")
    if path.suffix == ".json":
        data = json.loads(path.read_text())
        records: Iterable[dict] = data["incidents"] if isinstance(data, dict) else data
    elif path.suffix == ".csv":
        with path.open(newline="") as fh:
            records = list(csv.DictReader(fh))
    else:
        raise LoadError(f"{path}: expected .json or .csv")
    return sorted((_from_record(r) for r in records), key=lambda i: i.opened_at)


def in_window(incidents: list[Incident], start: datetime, end: datetime) -> list[Incident]:
    return [i for i in incidents if start <= i.opened_at < end]
