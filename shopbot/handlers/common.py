from aiogram.filters import BaseFilter
from aiogram.fsm.state import State, StatesGroup

DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")


class Checkout(StatesGroup):
    name = State()
    phone = State()
    address = State()
    note = State()
    confirm = State()


class NewProduct(StatesGroup):
    name_fa = State()
    name_tr = State()
    name_en = State()
    price = State()


class EditPrice(StatesGroup):
    price = State()


class PanelAccess(BaseFilter):
    """Passes `owner`: None for real admins, the visitor's own id in demo mode."""

    async def __call__(self, event, config):
        user_id = event.from_user.id
        if user_id in config.admins:
            return {"owner": None}
        return {"owner": user_id} if config.demo else False


def has_panel(user_id, config):
    return config.demo or user_id in config.admins


def clean_text(message, limit):
    text = (message.text or "").strip()
    return text if 0 < len(text) <= limit else None


def parse_phone(raw):
    phone = "".join(c for c in (raw or "").translate(DIGITS) if c not in " -().")
    digits = phone.removeprefix("+")
    return phone if digits.isascii() and digits.isdigit() and 7 <= len(digits) <= 15 else None


def parse_price(raw):
    value = (raw or "").translate(DIGITS).strip()
    if value.isascii() and value.isdigit() and 0 < int(value[:12]) and len(value) <= 9:
        return int(value)
    return None
