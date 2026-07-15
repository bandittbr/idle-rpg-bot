"""/start — onboards a user and creates their idle_progress row."""
from __future__ import annotations

import random
import json
from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from ..db import pool

router = Router(name="start")


WELCOME = (
    "🐉 <b>Welcome to Idle RPG!</b>\n\n"
    "You have been assigned a starter creature. Use /profile to see your team, "
    "/battle to hunt, and /shop to buy boosters.\n\n"
    "Your creatures fight for you even when you are offline — /claim to collect."
)


@router.message(CommandStart())
async def cmd_start(message: Message) -> None:
    user = message.from_user
    if user is None:
        return

    async with pool().acquire() as conn:
        async with conn.transaction():
            await conn.execute(
                """
                INSERT INTO users (telegram_id, username)
                VALUES ($1, $2)
                ON CONFLICT (telegram_id) DO UPDATE
                    SET last_seen_at = NOW(),
                        username = EXCLUDED.username
                """,
                user.id, user.username,
            )
            await conn.execute(
                """
                INSERT INTO idle_progress (owner_id) VALUES ($1)
                ON CONFLICT DO NOTHING
                """,
                user.id,
            )
            # Grant a starter if the user owns nothing.
            owned = await conn.fetchval(
                "SELECT COUNT(*) FROM user_creatures WHERE owner_id = $1", user.id
            )
            if owned == 0:
                starter_id = random.choice([1001, 1002, 1003])
                ivs = {k: random.randint(0, 15) for k in ("hp", "atk", "def", "spd")}
                await conn.execute(
                    """
                    INSERT INTO user_creatures
                        (owner_id, species_id, level, iv_stats, is_active)
                    VALUES ($1, $2, 5, $3::jsonb, TRUE)
                    """,
                    user.id, starter_id, json.dumps(ivs),
                )

    await message.answer(WELCOME)
