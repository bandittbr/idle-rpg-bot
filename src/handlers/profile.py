"""/profile — shows the user overview and lazy-computes energy."""
from __future__ import annotations

from aiogram import Router
from aiogram.filters import Command
from aiogram.types import Message

from ..db import pool
from ..services.energy import current_energy, energy_bar

router = Router(name="profile")


@router.message(Command("profile"))
async def cmd_profile(message: Message) -> None:
    user = message.from_user
    if user is None:
        return

    async with pool().acquire() as conn:
        u = await conn.fetchrow(
            """
            SELECT level, xp, energy, energy_max, energy_updated_at,
                   soft_currency, hard_currency, vip_tier
              FROM users WHERE telegram_id = $1
            """,
            user.id,
        )
        if u is None:
            await message.answer("Use /start first.")
            return

        active = await conn.fetch(
            """
            SELECT uc.level, uc.nickname, cs.name, cs.rarity
              FROM user_creatures uc
              JOIN creature_species cs ON cs.id = uc.species_id
             WHERE uc.owner_id = $1 AND uc.is_active
             ORDER BY cs.rarity DESC
             LIMIT 6
            """,
            user.id,
        )

    energy = current_energy(u["energy"], u["energy_max"], u["energy_updated_at"])
    bar = energy_bar(energy, u["energy_max"])

    team_lines = [
        f"  • L{row['level']} {row['nickname'] or row['name']} ({'★' * row['rarity']})"
        for row in active
    ] or ["  (empty)"]

    text = (
        f"<b>Profile</b>\n"
        f"Lv {u['level']}  ·  XP {u['xp']}\n"
        f"Energy {bar}  {energy}/{u['energy_max']}\n"
        f"💰 {u['soft_currency']}   💎 {u['hard_currency']}\n"
        f"VIP tier: {u['vip_tier']}\n\n"
        f"<b>Team</b>\n" + "\n".join(team_lines)
    )
    await message.answer(text)
