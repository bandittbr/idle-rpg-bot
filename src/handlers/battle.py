"""/battle — spawn a wild encounter, simulate, offer capture."""
from __future__ import annotations

import json
import random

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery

from ..db import pool
from ..services.battle import Combatant, effective_stat, simulate_battle
from ..services.capture import SpeciesCatch, attempt_capture

router = Router(name="battle")


async def _load_active(conn, user_id: int) -> Combatant | None:
    row = await conn.fetchrow(
        """
        SELECT uc.level, uc.iv_stats, uc.nickname,
               cs.name, cs.type_id, cs.base_hp, cs.base_atk, cs.base_def, cs.base_spd
          FROM user_creatures uc
          JOIN creature_species cs ON cs.id = uc.species_id
         WHERE uc.owner_id = $1 AND uc.is_active
         ORDER BY cs.rarity DESC
         LIMIT 1
        """,
        user_id,
    )
    if row is None:
        return None
    iv = json.loads(row["iv_stats"]) if isinstance(row["iv_stats"], str) else row["iv_stats"]
    return Combatant(
        hp=effective_stat(row["base_hp"], iv.get("hp", 0), row["level"]) * 3,
        atk=effective_stat(row["base_atk"], iv.get("atk", 0), row["level"]),
        defense=effective_stat(row["base_def"], iv.get("def", 0), row["level"]),
        spd=effective_stat(row["base_spd"], iv.get("spd", 0), row["level"]),
        type_id=row["type_id"],
        level=row["level"],
        name=row["nickname"] or row["name"],
    )


async def _pick_wild(conn, player_level: int) -> tuple[Combatant, dict]:
    row = await conn.fetchrow(
        """
        SELECT id, name, type_id, rarity, base_hp, base_atk, base_def, base_spd, catch_base_rate
          FROM creature_species
         WHERE rarity <= LEAST(5, GREATEST(1, $1 / 10 + 1))
         ORDER BY random()
         LIMIT 1
        """,
        player_level,
    )
    lvl = max(1, player_level + random.randint(-2, 2))
    wild = Combatant(
        hp=effective_stat(row["base_hp"], 8, lvl) * 3,
        atk=effective_stat(row["base_atk"], 8, lvl),
        defense=effective_stat(row["base_def"], 8, lvl),
        spd=effective_stat(row["base_spd"], 8, lvl),
        type_id=row["type_id"],
        level=lvl,
        name=row["name"],
    )
    return wild, dict(row)


@router.message(Command("battle"))
async def cmd_battle(message: Message) -> None:
    user = message.from_user
    if user is None:
        return

    async with pool().acquire() as conn:
        player = await _load_active(conn, user.id)
        if player is None:
            await message.answer("You have no active creature. Use /start.")
            return
        wild, species = await _pick_wild(conn, player.level)

    result = await simulate_battle(player, wild)

    lines = [f"⚔️ Encounter: <b>{wild.name}</b> Lv{wild.level}"]
    for entry in result["log"][:6]:
        crit = " 💥" if entry["crit"] else ""
        lines.append(
            f"{entry['attacker']} → {entry['defender']} : -{entry['dmg']}{crit}"
        )
    lines.append(f"\nResult: <b>{result['winner']}</b> in {result['turns']} turns")

    kb: list[list[InlineKeyboardButton]] = []
    if result["winner"] == "player":
        hp_ratio = 0.0  # wild fainted -> best capture rate
        kb = [[
            InlineKeyboardButton(
                text="🎯 Try capture",
                callback_data=f"cap:{species['id']}:{int(hp_ratio*100)}",
            )
        ]]
    await message.answer(
        "\n".join(lines),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=kb) if kb else None,
    )


@router.callback_query(F.data.startswith("cap:"))
async def cb_capture(cb: CallbackQuery) -> None:
    if cb.data is None or cb.from_user is None:
        return
    _, sid, hp_pct = cb.data.split(":")
    species_id = int(sid)
    hp_ratio = int(hp_pct) / 100.0

    async with pool().acquire() as conn:
        sp = await conn.fetchrow(
            "SELECT rarity, catch_base_rate FROM creature_species WHERE id=$1",
            species_id,
        )
        if sp is None:
            await cb.answer("Unknown species.", show_alert=True)
            return

        success, p = attempt_capture(
            hp_ratio,
            SpeciesCatch(rarity=sp["rarity"], catch_base_rate=float(sp["catch_base_rate"])),
            ball_bonus=1.0,
            luck_boost=1.0,
        )
        if success:
            ivs = {k: random.randint(0, 15) for k in ("hp", "atk", "def", "spd")}
            await conn.execute(
                """
                INSERT INTO user_creatures (owner_id, species_id, level, iv_stats)
                VALUES ($1, $2, 5, $3::jsonb)
                """,
                cb.from_user.id, species_id, json.dumps(ivs),
            )
            await cb.message.answer(f"✅ Captured! (chance {p:.0%})")
        else:
            await cb.message.answer(f"❌ It broke free… (chance {p:.0%})")
    await cb.answer()
