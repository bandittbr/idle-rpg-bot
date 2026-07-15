"""Gacha-style capture probability."""
from __future__ import annotations

import random
from dataclasses import dataclass


@dataclass
class SpeciesCatch:
    rarity: int          # 1..5
    catch_base_rate: float  # 0..1


def catch_probability(
    wild_hp_ratio: float,
    base_rate: float,
    rarity: int,
    ball_bonus: float = 1.0,
    luck_boost: float = 1.0,
) -> float:
    """Deterministic capture probability.

    Args:
        wild_hp_ratio:  0.0 (dying) .. 1.0 (full hp)
        base_rate:      species base catch rate (0..1)
        rarity:         1 (common) .. 5 (legendary)
        ball_bonus:     1.0 basic / 1.5 great / 2.5 ultra
        luck_boost:     active items (1.0 .. 2.0)
    """
    hp_factor = (1.0 - wild_hp_ratio) * 0.7 + 0.3
    rarity_penalty = 1.0 / (1.0 + (rarity - 1) * 0.6)
    p = base_rate * hp_factor * rarity_penalty * ball_bonus * luck_boost
    return min(max(p, 0.001), 0.98)


def attempt_capture(
    wild_hp_ratio: float,
    species: SpeciesCatch,
    ball_bonus: float = 1.0,
    luck_boost: float = 1.0,
) -> tuple[bool, float]:
    p = catch_probability(
        wild_hp_ratio, species.catch_base_rate, species.rarity, ball_bonus, luck_boost
    )
    return random.random() < p, p
