"""Apply a purchased SKU to a user (idempotent)."""
from __future__ import annotations

from ..db import pool

# sku -> (item_id delta OR direct currency delta)
SKU_EFFECTS: dict[str, dict] = {
    "starter_pack":  {"gems": 500,  "item_ids": [3]},         # 500 gems + Ultra Ball
    "xp_potion_1h":  {"item_ids": [10]},
    "lucky_charm":   {"item_ids": [11]},
    "time_skip_2h":  {"item_ids": [20]},
    "gem_bundle_s":  {"gems": 500},
    "gem_bundle_l":  {"gems": 6000},
    "skin_pyrelord": {"item_ids": [30]},
}


async def apply_sku(user_id: int, sku: str, provider: str, provider_ref: str,
                    amount_minor: int, currency: str) -> bool:
    """Idempotent by (provider, provider_ref). Returns True if newly applied."""
    effect = SKU_EFFECTS.get(sku)
    if effect is None:
        return False

    async with pool().acquire() as conn:
        async with conn.transaction():
            inserted = await conn.fetchrow(
                """
                INSERT INTO payments
                    (owner_id, provider, provider_ref, amount_minor, currency, sku, status)
                VALUES ($1, $2, $3, $4, $5, $6, 'paid')
                ON CONFLICT DO NOTHING
                RETURNING id
                """,
                user_id, provider, provider_ref, amount_minor, currency, sku,
            )
            if inserted is None:
                return False

            if "gems" in effect:
                await conn.execute(
                    "UPDATE users SET hard_currency = hard_currency + $2 WHERE telegram_id = $1",
                    user_id, effect["gems"],
                )
            for item_id in effect.get("item_ids", []):
                await conn.execute(
                    """
                    INSERT INTO user_inventory (owner_id, item_id, qty)
                    VALUES ($1, $2, 1)
                    ON CONFLICT (owner_id, item_id) DO UPDATE
                        SET qty = user_inventory.qty + 1
                    """,
                    user_id, item_id,
                )
    return True
