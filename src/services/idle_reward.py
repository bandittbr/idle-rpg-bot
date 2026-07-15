"""Closed-form idle reward accumulation.

Offline progress must NOT simulate battles turn-by-turn. Compute a scalar
per (zone, elapsed_seconds) and materialize on claim.
"""
from __future__ import annotations

from datetime import datetime, timezone


# Per-zone rates (xp/s, gold/s). Extend via DB later.
ZONE_TABLE: dict[int, tuple[float, float]] = {
    1: (0.6, 0.4),
    2: (1.2, 0.9),
    3: (2.5, 1.8),
    4: (5.0, 3.6),
    5: (10.0, 7.0),
}

# Cap idle catch-up to avoid clock-manipulation abuse.
MAX_IDLE_SECONDS = 24 * 3600


def compute_idle_rewards(zone_id: int, since: datetime, now: datetime | None = None) -> dict:
    now = now or datetime.now(tz=timezone.utc)
    if since.tzinfo is None:
        since = since.replace(tzinfo=timezone.utc)
    elapsed = max(0.0, (now - since).total_seconds())
    elapsed = min(elapsed, MAX_IDLE_SECONDS)

    xp_rate, gold_rate = ZONE_TABLE.get(zone_id, (0.5, 0.3))
    xp = int(xp_rate * elapsed)
    gold = int(gold_rate * elapsed)
    return {"elapsed_seconds": int(elapsed), "xp": xp, "gold": gold}
