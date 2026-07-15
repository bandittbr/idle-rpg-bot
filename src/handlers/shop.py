"""/shop — Telegram Stars invoices for consumables, boosts, cosmetics."""
from __future__ import annotations

from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    LabeledPrice,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
    PreCheckoutQuery,
)

router = Router(name="shop")


# sku -> (title, description, stars_amount, payload)
CATALOG: dict[str, dict] = {
    "starter_pack":  {"title": "Starter Pack",       "desc": "500 gems + guaranteed rare", "stars": 99},
    "xp_potion_1h":  {"title": "XP Potion 1h (x2)",  "desc": "Double XP for 60min",         "stars": 40},
    "lucky_charm":   {"title": "Lucky Charm 30min",  "desc": "+50% catch rate",             "stars": 50},
    "time_skip_2h":  {"title": "Time Skip 2h",       "desc": "Instantly claim 2h idle",     "stars": 30},
    "gem_bundle_s":  {"title": "500 Gems",           "desc": "Hard currency small pack",    "stars": 100},
    "gem_bundle_l":  {"title": "6000 Gems",          "desc": "Best value bundle",           "stars": 999},
    "skin_pyrelord": {"title": "Skin: Pyrelord Neon","desc": "Exclusive cosmetic",          "stars": 250},
}


@router.message(Command("shop"))
async def cmd_shop(message: Message) -> None:
    rows = [
        [InlineKeyboardButton(text=f"⭐ {v['stars']}  {v['title']}", callback_data=f"buy:{sku}")]
        for sku, v in CATALOG.items()
    ]
    await message.answer(
        "<b>Shop</b>\nAll prices in Telegram Stars.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows),
    )


@router.callback_query(F.data.startswith("buy:"))
async def cb_buy(cb: CallbackQuery) -> None:
    if cb.data is None or cb.message is None:
        return
    sku = cb.data.split(":", 1)[1]
    item = CATALOG.get(sku)
    if item is None:
        await cb.answer("Unknown item.", show_alert=True)
        return

    await cb.message.answer_invoice(
        title=item["title"],
        description=item["desc"],
        payload=f"sku:{sku}",
        provider_token="",           # empty -> Telegram Stars
        currency="XTR",              # Stars
        prices=[LabeledPrice(label=item["title"], amount=item["stars"])],
    )
    await cb.answer()


@router.pre_checkout_query()
async def pre_checkout(q: PreCheckoutQuery) -> None:
    # Always OK; real inventory/anti-fraud in payment webhook / successful handler.
    await q.answer(ok=True)


@router.message(F.successful_payment)
async def on_success(message: Message) -> None:
    """Grant the item. Full billing reconciliation lives in payments module."""
    sp = message.successful_payment
    if sp is None or message.from_user is None:
        return
    payload = sp.invoice_payload  # 'sku:xxx'
    if not payload.startswith("sku:"):
        return
    sku = payload.split(":", 1)[1]
    # TODO: idempotent insert into payments + grant via services.grant.apply_sku
    await message.answer(f"✅ Purchase confirmed: <b>{CATALOG[sku]['title']}</b>")
