"""Bot entrypoint."""
from __future__ import annotations

import asyncio
import logging
import sys

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode

from .config import settings
from .db import init_pool, close_pool
from .redis_client import get_redis, close_redis
from .handlers import build_root_router
from .services.catalog_cache import warm_type_matrix


async def main() -> None:
    logging.basicConfig(
        level=settings.log_level,
        format="%(asctime)s %(levelname)s %(name)s :: %(message)s",
    )
    log = logging.getLogger("bot")

    bot = Bot(
        token=settings.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()
    dp.include_router(build_root_router())

    await init_pool()
    get_redis()  # warm client
    await warm_type_matrix()

    log.info("Bot ready. Starting long-polling…")
    try:
        await dp.start_polling(bot, handle_signals=True)
    finally:
        await bot.session.close()
        await close_redis()
        await close_pool()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        sys.exit(0)
