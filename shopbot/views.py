from html import escape

from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery, Message

from .keyboards import name
from .texts import money, t


def items_text(items, lang, currency):
    return "\n".join(
        f"• {escape(name(i, lang))} × {i['qty']} = {money(i['price'] * i['qty'], currency)}"
        for i in items)


def cart_total(items):
    return sum(i["price"] * i["qty"] for i in items)


def cart_text(items, lang, currency):
    return (f"<b>{t(lang, 'cart_title')}</b>\n\n{items_text(items, lang, currency)}\n\n"
            f"<b>{t(lang, 'total')}: {money(cart_total(items), currency)}</b>")


def details_text(data, lang):
    keys = ["name", "phone", "address"] + (["note"] if data["note"] else [])
    return "\n".join(f"{t(lang, k)}: {escape(data[k])}" for k in keys)


def order_text(order, items, lang, currency):
    return (f"<b>{t(lang, 'order')} #{order['id']}</b> · {t(lang, 'st_' + order['status'])}\n"
            f"{order['created_at']} UTC\n\n{items_text(items, lang, currency)}\n"
            f"<b>{t(lang, 'total')}: {money(order['total'], currency)}</b>\n\n"
            f"{details_text(order, lang)}")


async def show(cb: CallbackQuery, text, markup=None):
    """Update the message under the button, or send a new one if it can't be edited."""
    if isinstance(cb.message, Message):
        try:
            await cb.message.edit_text(text, reply_markup=markup)
            return
        except TelegramBadRequest as e:
            if "not modified" in str(e):
                return
    await cb.bot.send_message(cb.from_user.id, text, reply_markup=markup)
