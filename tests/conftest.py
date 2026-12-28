import itertools
from datetime import datetime, timezone

import pytest
from aiogram import Bot
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.base import BaseSession
from aiogram.methods import AnswerCallbackQuery, EditMessageText, SendDocument, SendMessage
from aiogram.types import CallbackQuery, Chat, Contact, Message, Update, User

from shopbot.app import build_dispatcher
from shopbot.config import Config
from shopbot.db import Database
from shopbot.handlers import admin, customer
from shopbot.keyboards import InlineKeyboardMarkup

ADMIN, ALICE, BOB = 1, 100, 200


class FakeSession(BaseSession):
    def __init__(self):
        super().__init__()
        self.sent = []
        self.ids = itertools.count(1000)

    async def make_request(self, bot, method, timeout=None):
        self.sent.append(method)
        if isinstance(method, (SendMessage, EditMessageText, SendDocument)):
            return Message(message_id=next(self.ids), date=datetime.now(timezone.utc),
                           chat=Chat(id=method.chat_id, type="private"))
        return True

    async def close(self):
        pass

    async def stream_content(self, *args, **kwargs):
        yield b""


class Client:
    def __init__(self, dp, bot):
        self.dp, self.bot, self.ids = dp, bot, itertools.count(1)

    def _message(self, user_id, chat_type="private", **kw):
        return Message(message_id=next(self.ids), date=datetime.now(timezone.utc),
                       chat=Chat(id=user_id, type=chat_type), **kw)

    async def _feed(self, **kw):
        self.bot.session.sent.clear()
        await self.dp.feed_update(self.bot, Update(update_id=next(self.ids), **kw))
        return list(self.bot.session.sent)

    async def say(self, user_id, text=None, phone=None, chat_type="private"):
        user = User(id=user_id, is_bot=False, first_name="U", language_code="en")
        contact = Contact(phone_number=phone, first_name="U") if phone else None
        return await self._feed(message=self._message(
            user_id, chat_type, from_user=user, text=text, contact=contact))

    async def tap(self, user_id, data):
        user = User(id=user_id, is_bot=False, first_name="U", language_code="en")
        data = data if isinstance(data, str) else data.pack()
        return await self._feed(callback_query=CallbackQuery(
            id="1", from_user=user, chat_instance="x", data=data,
            message=self._message(user_id, text="old")))


def texts(calls, to=None):
    return "\n".join(c.text for c in calls if isinstance(c, (SendMessage, EditMessageText))
                     and (to is None or c.chat_id == to))


def alerts(calls):
    return [c.text for c in calls if isinstance(c, AnswerCallbackQuery) and c.show_alert]


def buttons(calls):
    return [b.callback_data for c in calls
            if isinstance(getattr(c, "reply_markup", None), InlineKeyboardMarkup)
            for row in c.reply_markup.inline_keyboard for b in row]


def make_client(**overrides):
    for router in (admin.router, customer.router):
        router._parent_router = None
    config = Config(token="42:TEST", admins=frozenset({ADMIN}), shop_name="Test <Shop>",
                    contact="@test", **overrides)
    db = Database(":memory:")
    bot = Bot(config.token, session=FakeSession(), default=DefaultBotProperties(parse_mode="HTML"))
    client = Client(build_dispatcher(db, config), bot)
    client.db = db
    return client


@pytest.fixture
def client():
    return make_client()


@pytest.fixture
def demo():
    return make_client(demo=True)
