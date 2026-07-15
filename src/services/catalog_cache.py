"""Warm the type-effectiveness matrix into Redis on startup."""
from __future__ import annotations

from ..db import pool
from ..redis_client import get_redis


async def warm_type_matrix() -> int:
    r = get_redis()
    async with pool().acquire() as conn:
        rows = await conn.fetch(
            "SELECT attacker_type, defender_type, multiplier FROM type_effectiveness"
        )
    if not rows:
        return 0
    pipe = r.pipeline()
    for row in rows:
        key = f"tm:{row['attacker_type']}:{row['defender_type']}"
        pipe.set(key, str(float(row["multiplier"])), ex=24 * 3600)
    await pipe.execute()
    return len(rows)
