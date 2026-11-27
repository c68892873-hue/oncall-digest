"""Data model for incidents pulled from an on-call export."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Optional


SEVERITIES = ("SEV1", "SEV2", "SEV3", "SEV4")


@dataclass
class Incident:
    id: str
    title: str
    service: str
    severity: str
    opened_at: datetime
    acknowledged_at: Optional[datetime] = None
    resolved_at: Optional[datetime] = None
    responder: Optional[str] = None
    tags: list[str] = field(default_factory=list)

    @property
    def is_resolved(self) -> bool:
        return self.resolved_at is not None

    @property
    def time_to_ack(self) -> Optional[timedelta]:
        if self.acknowledged_at is None:
            return None
        return self.acknowledged_at - self.opened_at

    @property
    def time_to_resolve(self) -> Optional[timedelta]:
        if self.resolved_at is None:
            return None
        return self.resolved_at - self.opened_at

    def severity_rank(self) -> int:
        try:
            return SEVERITIES.index(self.severity)
        except ValueError:
            return len(SEVERITIES)
