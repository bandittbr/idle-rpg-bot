"""Asyncpg connection pool. Compatible with PgBouncer transaction mode."""
from __future__ import annotations

import asyncpg
from typing import Optional

from .config import settings

_pool: Optional[asyncpg.Pool] = None


async def init_pool(min_size: int = 2, max_size: int = 20) -> asyncpg.Pool:
    global _pool
    if _pool is None:
        _pool = await asyncpg.create_pool(
            dsn=settings.database_url,
            min_size=min_size,
            max_size=max_size,
            # PgBouncer transaction mode: no prepared statements at server level
            statement_cache_size=0,
        )
    return _pool


def pool() -> asyncpg.Pool:
    if _pool is None:
        raise RuntimeError("DB pool not initialized. Call init_pool() first.")
    return _pool


async def close_pool() -> None:
    global _pool
    if _pool is not None:
        await _pool.close()
        _pool = None
