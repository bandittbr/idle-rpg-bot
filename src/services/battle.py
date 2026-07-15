"""Turn-based battle engine used when the player is actively watching.

For offline / idle progression see services.idle_reward which uses
closed-form scalar formulas — never simulate turn-by-turn for offline.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Optional

from ..redis_client import get_redis


@dataclass
class Combatant:
    hp: int
    atk: int
    defense: int
    spd: int
    type_id: int
    level: int
    name: str = "?"
    max_hp: int = field(init=False)

    def __post_init__(self) -> None:
        self.max_hp = self.hp


async def type_multiplier(atk_type: int, def_type: int) -> float:
    r = get_redis()
    key = f"tm:{atk_type}:{def_type}"
    cached = await r.get(key)
    if cached is not None:
        return float(cached)
    # Caller is responsible for warming the cache on startup.
    return 1.0


def effective_stat(base: int, iv: int, level: int) -> int:
    """Pokemon-flavored stat formula."""
    return int(((2 * base + iv) * level) / 100) + 5


async def resolve_damage(attacker: Combatant, defender: Combatant) -> tuple[int, bool, float]:
    mult = await type_multiplier(attacker.type_id, defender.type_id)
    crit = 1.5 if random.random() < 0.0625 else 1.0
    variance = random.uniform(0.85, 1.00)
    raw = (
        ((2 * attacker.level / 5 + 2) * attacker.atk / max(defender.defense, 1)) / 50
    ) + 2
    dmg = max(1, int(raw * mult * crit * variance))
    return dmg, crit > 1.0, mult


async def simulate_battle(player: Combatant, wild: Combatant, max_turns: int = 50) -> dict:
    turns = 0
    log: list[dict] = []

    order = (
        [(player, wild), (wild, player)]
        if player.spd >= wild.spd
        else [(wild, player), (player, wild)]
    )

    while player.hp > 0 and wild.hp > 0 and turns < max_turns:
        for atk, dfd in order:
            if atk.hp <= 0 or dfd.hp <= 0:
                continue
            dmg, crit, mult = await resolve_damage(atk, dfd)
            dfd.hp -= dmg
            log.append({
                "attacker": atk.name,
                "defender": dfd.name,
                "dmg": dmg,
                "crit": crit,
                "type_mult": mult,
                "defender_hp": max(dfd.hp, 0),
            })
        turns += 1

    return {
        "winner": "player" if wild.hp <= 0 else "wild" if player.hp <= 0 else "draw",
        "turns": turns,
        "player_hp_left": max(player.hp, 0),
        "wild_hp_left": max(wild.hp, 0),
        "log": log,
    }
