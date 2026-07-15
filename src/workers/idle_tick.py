"""Idle progression worker.

Materializes pending XP/gold for online users on a slow interval.
Design notes:
- Loops only over recently-active users (last_seen_at < 7d).
- Uses SELECT ... FOR UPDATE SKIP LOCKED so N workers scale horizontally.
- Never simulates battles — uses closed-form rate * elapsed.
"""
from __future__ import annotations

import asyncio
import logging

from ..config import settings
from ..db import init_pool, pool, close_pool
from ..redis_client import close_redis
from ..services.idle_reward import compute_idle_rewards

log = logging.getLogger("worker.idle_tick")

BATCH_SIZE = 500


async def _process_batch() -> int:
    processed = 0
    async with pool().acquire() as conn:
        async with conn.transaction():
            rows = await conn.fetch(
                """
                SELECT owner_id, zone_id, last_claim_at
                  FROM idle_progress
                 WHERE last_claim_at < NOW() - INTERVAL '1 minute'
                   AND owner_id IN (
                       SELECT telegram_id FROM users
                        WHERE last_seen_at > NOW() - INTERVAL '7 days'
                          AND banned = FALSE
                   )
                 ORDER BY last_claim_at
                 LIMIT $1
                 FOR UPDATE SKIP LOCKED
                """,
                BATCH_SIZE,
            )
            for row in rows:
                rewards = compute_idle_rewards(row["zone_id"], row["last_claim_at"])
                await conn.execute(
                    """
                    UPDATE idle_progress
                       SET pending_xp   = pending_xp   + $2,
                           pending_gold = pending_gold + $3,
                           last_claim_at = NOW()
                     WHERE owner_id = $1
                    """,
                    row["owner_id"], rewards["xp"], rewards["gold"],
                )
                processed += 1
    return processed


async def main() -> None:
    logging.basicConfig(level=settings.log_level)
    await init_pool()
    log.info("Idle tick worker up (interval=%ss)", settings.idle_tick_interval_seconds)
    try:
        while True:
            try:
                n = await _process_batch()
                if n:
                    log.info("tick: %d users processed", n)
            except Exception:  # noqa: BLE001
                log.exception("tick error")
            await asyncio.sleep(settings.idle_tick_interval_seconds)
    finally:
        await close_redis()
        await close_pool()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        pass
