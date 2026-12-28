from aiogram import Dispatcher, F

from .handlers import admin, customer
from .texts import LANGS


async def add_language(handler, event, data):
    user = data.get("event_from_user")
    lang = data["db"].get_lang(user.id) if user else None
    if not lang:
        code = (user.language_code or "")[:2] if user else ""
        lang = code if code in LANGS else "en"
    data["lang"] = lang
    return await handler(event, data)


def build_dispatcher(db, config) -> Dispatcher:
    dp = Dispatcher(db=db, config=config)
    dp.message.filter(F.chat.type == "private")
    dp.update.middleware(add_language)
    dp.include_routers(admin.router, customer.router)
    return dp
