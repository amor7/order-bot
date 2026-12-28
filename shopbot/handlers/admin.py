import csv
import io
import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, StateFilter
from aiogram.fsm.context import FSMContext
from aiogram.types import BufferedInputFile, CallbackQuery, Message

from .. import keyboards as kb
from .. import views
from ..keyboards import Adm, Status
from ..texts import every, money, t
from .common import EditPrice, NewProduct, PanelAccess, clean_text, has_panel, parse_price

router = Router()
router.message.filter(PanelAccess())
router.callback_query.filter(PanelAccess())
log = logging.getLogger(__name__)

EDITING = {"add", "add_to", "price", "toggle", "delete", "delete_yes"}


def home_text(lang, owner):
    text = f"<b>{t(lang, 'admin_title')}</b>"
    return text if owner is None else f"{text}\n{t(lang, 'admin_demo')}"


@router.message(Command("admin"))
@router.message(F.text.in_(every("btn_admin")))
async def panel(message: Message, state: FSMContext, lang, owner):
    await state.clear()
    await message.answer(home_text(lang, owner), reply_markup=kb.admin_home(lang))


@router.callback_query(Adm.filter(F.do.in_(EDITING)), lambda _, owner: owner is not None)
async def demo_block(cb: CallbackQuery, lang):
    await cb.answer(t(lang, "read_only"), show_alert=True)


@router.callback_query(Adm.filter(F.do == "home"))
async def home(cb: CallbackQuery, lang, owner):
    await views.show(cb, home_text(lang, owner), kb.admin_home(lang))
    await cb.answer()


@router.callback_query(Adm.filter(F.do.in_({"new", "all"})))
async def orders(cb: CallbackQuery, callback_data: Adm, db, config, lang, owner):
    rows = db.orders("new" if callback_data.do == "new" else None, owner, 20)
    text = t(lang, f"adm_{callback_data.do}") if rows else t(lang, "no_orders")
    await views.show(cb, text, kb.admin_orders(rows, lang, config.currency))
    await cb.answer()


@router.callback_query(Adm.filter(F.do == "order"))
async def one_order(cb: CallbackQuery, callback_data: Adm, db, config, lang, owner):
    order = db.order(callback_data.id, owner)
    if order:
        await show_order(cb, order, db, config, lang)
        await cb.answer()
    else:
        await cb.answer(t(lang, "stale"), show_alert=True)


async def show_order(cb, order, db, config, lang):
    text = views.order_text(order, db.order_items(order["id"]), lang, config.currency)
    await views.show(cb, text, kb.order_actions(order, lang))


@router.callback_query(Status.filter())
async def change_status(cb: CallbackQuery, callback_data: Status, db, config, lang, owner):
    changed = db.set_status(callback_data.id, callback_data.to, owner)
    order = db.order(callback_data.id, owner)
    if not order:
        await cb.answer(t(lang, "stale"), show_alert=True)
        return
    await show_order(cb, order, db, config, lang)
    if not changed:
        await cb.answer(t(lang, "stale"), show_alert=True)
        return
    await cb.answer(t(lang, "saved"))
    customer_lang = db.get_lang(order["user_id"]) or "en"
    status = t(customer_lang, "st_" + order["status"])
    try:
        await cb.bot.send_message(order["user_id"],
                                  t(customer_lang, "status_changed", id=order["id"], status=status))
    except TelegramAPIError as e:
        log.warning("order %s: could not notify the customer: %s", order["id"], e)


@router.callback_query(Adm.filter(F.do == "stats"))
async def stats(cb: CallbackQuery, db, config, lang, owner):
    day, month, top = db.stats(owner)
    lines = [f"<b>{t(lang, 'adm_stats')}</b>", ""]
    for key, row in (("stat_day", day), ("stat_month", month)):
        lines.append(f"{t(lang, key)}: {row['n']} {t(lang, 'stat_orders')} · "
                     f"{money(row['total'], config.currency)}")
    if top:
        lines += ["", f"<b>{t(lang, 'stat_top')}</b>"]
        lines += [f"• {views.escape(kb.name(r, lang))} × {r['qty']}" for r in top]
    await views.show(cb, "\n".join(lines), kb.admin_home(lang))
    await cb.answer()


def csv_cell(value):
    # keep spreadsheets from running customer text as a formula
    text = str(value)
    return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text


@router.callback_query(Adm.filter(F.do == "export"))
async def export(cb: CallbackQuery, db, lang, owner):
    rows = db.orders(owner=owner, limit=10000)
    if not rows:
        await cb.answer(t(lang, "no_orders"), show_alert=True)
        return
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["id", "created_at_utc", "status", "name", "phone", "address", "note",
                     "items", "total"])
    for o in rows:
        items = "; ".join(f"{kb.name(i, lang)} x{i['qty']}" for i in db.order_items(o["id"]))
        writer.writerow([csv_cell(v) for v in (o["id"], o["created_at"], o["status"], o["name"],
                                               o["phone"], o["address"], o["note"], items, o["total"])])
    file = BufferedInputFile(out.getvalue().encode("utf-8-sig"), "orders.csv")
    await cb.bot.send_document(cb.from_user.id, file)
    await cb.answer()


@router.callback_query(Adm.filter(F.do == "products"))
async def products(cb: CallbackQuery, db, config, lang):
    await views.show(cb, t(lang, "adm_products"),
                     kb.admin_products(db.products(only_available=False), lang, config.currency))
    await cb.answer()


@router.callback_query(Adm.filter(F.do.in_({"product", "toggle", "delete", "delete_yes", "price"})))
async def product(cb: CallbackQuery, callback_data: Adm, state: FSMContext, db, config, lang):
    row = db.product(callback_data.id)
    if not row:
        await cb.answer(t(lang, "stale"), show_alert=True)
        return
    do = callback_data.do
    title = views.escape(kb.name(row, lang))
    if do == "price":
        await state.set_state(EditPrice.price)
        await state.update_data(product_id=row["id"])
        await cb.bot.send_message(cb.from_user.id, t(lang, "ask_price", currency=config.currency),
                                  reply_markup=kb.cancel(lang))
    elif do == "delete":
        await views.show(cb, t(lang, "adm_delete_sure", name=title), kb.delete_sure(row, lang))
    elif do == "delete_yes":
        db.delete_product(row["id"])
        await products(cb, db, config, lang)
        return
    else:
        if do == "toggle":
            db.toggle_product(row["id"])
            row = db.product(row["id"])
        await views.show(cb, f"<b>{title}</b>\n{money(row['price'], config.currency)}",
                         kb.admin_product(row, lang))
    await cb.answer()


@router.callback_query(Adm.filter(F.do == "add"))
async def add(cb: CallbackQuery, db, lang):
    await views.show(cb, t(lang, "ask_category"), kb.pick_category(db.categories(), lang))
    await cb.answer()


@router.callback_query(Adm.filter(F.do == "add_to"))
async def add_to(cb: CallbackQuery, callback_data: Adm, state: FSMContext, lang):
    await state.set_state(NewProduct.name_fa)
    await state.set_data({"category_id": callback_data.id})
    await cb.bot.send_message(cb.from_user.id, t(lang, "ask_name_fa"), reply_markup=kb.cancel(lang))
    await cb.answer()


@router.message(StateFilter(NewProduct.name_fa, NewProduct.name_tr, NewProduct.name_en),
                ~F.text.in_(every("btn_cancel")))
async def got_product_name(message: Message, state: FSMContext, config, lang):
    text = clean_text(message, 60)
    if not text:
        await message.answer(t(lang, "bad_text", max=60))
        return
    step = (await state.get_state()).split(":")[1]
    await state.update_data({step: text})
    following = {"name_fa": NewProduct.name_tr, "name_tr": NewProduct.name_en,
                 "name_en": NewProduct.price}[step]
    await state.set_state(following)
    question = {"name_fa": "ask_name_tr", "name_tr": "ask_name_en"}.get(step)
    await message.answer(t(lang, question) if question
                         else t(lang, "ask_price", currency=config.currency))


@router.message(StateFilter(NewProduct.price, EditPrice.price), ~F.text.in_(every("btn_cancel")))
async def got_price(message: Message, state: FSMContext, db, config, lang):
    price = parse_price(message.text)
    if price is None:
        await message.answer(t(lang, "bad_price"))
        return
    data = await state.get_data()
    if await state.get_state() == EditPrice.price.state:
        db.set_price(data["product_id"], price)
    else:
        db.add_product(data["category_id"], data["name_fa"], data["name_tr"], data["name_en"], price)
    await state.clear()
    await message.answer(t(lang, "saved"),
                         reply_markup=kb.main_menu(lang, has_panel(message.from_user.id, config)))
    await message.answer(t(lang, "adm_products"), reply_markup=kb.admin_products(
        db.products(only_available=False), lang, config.currency))
