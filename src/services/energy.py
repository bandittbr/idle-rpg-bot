"""Lazy energy regeneration: computed on read, never scheduled."""
from __future__ import annotations

from datetime import datetime, timezone

from ..config import settings


def current_energy(stored_energy: int, energy_max: int, updated_at: datetime) -> int:
    """Regen 1 point every ENERGY_REGEN_SECONDS_PER_POINT."""
    now = datetime.now(tz=timezone.utc)
    if updated_at.tzinfo is None:
        updated_at = updated_at.replace(tzinfo=timezone.utc)
    delta = (now - updated_at).total_seconds()
    if delta <= 0 or stored_energy >= energy_max:
        return min(stored_energy, energy_max)
    regen = int(delta // settings.energy_regen_seconds_per_point)
    return min(stored_energy + regen, energy_max)


def energy_bar(current: int, maximum: int, width: int = 10) -> str:
    filled = int((current / maximum) * width) if maximum else 0
    return "█" * filled + "░" * (width - filled)
