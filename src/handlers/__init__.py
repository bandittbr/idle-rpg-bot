from aiogram import Router
from . import start, battle, shop, profile

def build_root_router() -> Router:
    root = Router(name="root")
    root.include_router(start.router)
    root.include_router(profile.router)
    root.include_router(battle.router)
    root.include_router(shop.router)
    return root
