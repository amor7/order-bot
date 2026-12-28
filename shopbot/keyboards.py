from aiogram.filters.callback_data import CallbackData
from aiogram.types import InlineKeyboardMarkup, KeyboardButton, ReplyKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from .db import FLOW
from .texts import LANGS, money, t


class Lang(CallbackData, prefix="lang"):
    code: str


class Cat(CallbackData, prefix="cat"):
    id: int


class Item(CallbackData, prefix="item"):
    id: int
    delta: int = 0


class Cart(CallbackData, prefix="cart"):
    do: str
    id: int = 0


class Adm(CallbackData, prefix="adm"):
    do: str
    id: int = 0


class Status(CallbackData, prefix="st"):
    id: int
    to: str


def name(row, lang):
    return row[f"name_{lang}"]


def _grid(buttons, width=1) -> InlineKeyboardMarkup:
    kb = InlineKeyboardBuilder()
    for text, data in buttons:
        kb.button(text=text, callback_data=data)
    return kb.adjust(width).as_markup()


def _reply(rows) -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(keyboard=rows, resize_keyboard=True)


def languages():
    return _grid([(title, Lang(code=code)) for code, title in LANGS.items()])


def main_menu(lang, admin=False):
    def b(key):
        return KeyboardButton(text=t(lang, key))

    rows = [[b("btn_menu"), b("btn_cart")], [b("btn_orders"), b("btn_contact")], [b("btn_lang")]]
    if admin:
        rows[-1].append(b("btn_admin"))
    return _reply(rows)


def cancel(lang, skip=False, phone=False):
    rows = [[KeyboardButton(text=t(lang, "btn_cancel"))]]
    if skip:
        rows.insert(0, [KeyboardButton(text=t(lang, "btn_skip"))])
    if phone:
        rows.insert(0, [KeyboardButton(text=t(lang, "btn_phone"), request_contact=True)])
    return _reply(rows)


def categories(rows, lang):
    return _grid([(name(r, lang), Cat(id=r["id"])) for r in rows], 2)


def products(rows, lang, currency):
    buttons = [(f"{name(r, lang)} · {money(r['price'], currency)}", Item(id=r["id"])) for r in rows]
    return _grid(buttons + [(t(lang, "btn_back"), Cat(id=0))])


def product(row, qty, lang):
    kb = InlineKeyboardBuilder()
    if qty:
        kb.button(text="➖", callback_data=Item(id=row["id"], delta=-1))
        kb.button(text="➕", callback_data=Item(id=row["id"], delta=1))
    else:
        kb.button(text=t(lang, "btn_add"), callback_data=Item(id=row["id"], delta=1))
    kb.button(text=t(lang, "btn_back"), callback_data=Cat(id=row["category_id"]))
    kb.button(text=t(lang, "btn_cart"), callback_data=Cart(do="show"))
    return kb.adjust(2 if qty else 1, 2).as_markup()


def cart(items, lang):
    kb = InlineKeyboardBuilder()
    for i in items:
        kb.button(text="➖", callback_data=Cart(do="dec", id=i["id"]))
        kb.button(text=f"{name(i, lang)} × {i['qty']}", callback_data=Cart(do="inc", id=i["id"]))
        kb.button(text="➕", callback_data=Cart(do="inc", id=i["id"]))
    kb.button(text=t(lang, "btn_checkout"), callback_data=Cart(do="checkout"))
    kb.button(text=t(lang, "btn_clear"), callback_data=Cart(do="clear"))
    return kb.adjust(*[3] * len(items), 1, 1).as_markup()


def confirm(lang, total):
    return _grid([(t(lang, "btn_confirm"), Cart(do="place", id=total)),
                  (t(lang, "btn_cancel"), Cart(do="abort"))])


def admin_home(lang):
    keys = ("new", "all", "products", "stats", "export")
    return _grid([(t(lang, f"adm_{k}"), Adm(do=k)) for k in keys], 2)


def admin_orders(orders, lang, currency):
    buttons = [(f"#{o['id']} · {money(o['total'], currency)} · {t(lang, 'st_' + o['status'])}",
                Adm(do="order", id=o["id"])) for o in orders]
    return _grid(buttons + [(t(lang, "btn_back"), Adm(do="home"))])


def order_actions(order, lang):
    buttons = [(t(lang, f"do_{s}"), Status(id=order["id"], to=s)) for s in FLOW[order["status"]]]
    return _grid(buttons + [(t(lang, "adm_all"), Adm(do="all"))], 2)


def admin_products(rows, lang, currency):
    buttons = [(f"{'✅' if r['available'] else '🚫'} {name(r, lang)} · {money(r['price'], currency)}",
                Adm(do="product", id=r["id"])) for r in rows]
    return _grid(buttons + [(t(lang, "adm_add"), Adm(do="add")), (t(lang, "btn_back"), Adm(do="home"))])


def admin_product(row, lang):
    toggle = "adm_hide" if row["available"] else "adm_show"
    return _grid([
        (t(lang, "adm_price"), Adm(do="price", id=row["id"])),
        (t(lang, toggle), Adm(do="toggle", id=row["id"])),
        (t(lang, "adm_delete"), Adm(do="delete", id=row["id"])),
        (t(lang, "btn_back"), Adm(do="products")),
    ], 2)


def delete_sure(row, lang):
    return _grid([(t(lang, "adm_yes_delete"), Adm(do="delete_yes", id=row["id"])),
                  (t(lang, "btn_back"), Adm(do="product", id=row["id"]))])


def pick_category(rows, lang):
    return _grid([(name(r, lang), Adm(do="add_to", id=r["id"])) for r in rows], 2)
