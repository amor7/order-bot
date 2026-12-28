import logging

from aiogram import F, Router
from aiogram.exceptions import TelegramAPIError
from aiogram.filters import Command, CommandStart
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, Message

from .. import keyboards as kb
from .. import views
from ..keyboards import Cart, Cat, Item, Lang
from ..texts import CHOOSE_LANG, LANGS, every, money, t
from .common import Checkout, clean_text, has_panel, parse_phone

router = Router()
log = logging.getLogger(__name__)


@router.message(CommandStart())
async def start(message: Message, state: FSMContext, db, config, lang):
    await state.clear()
    if db.get_lang(message.from_user.id):
        await greet(message.bot, message.from_user.id, config, lang)
    else:
        await message.answer(CHOOSE_LANG, reply_markup=kb.languages())


async def greet(bot, user_id, config, lang):
    text = t(lang, "welcome", shop=views.escape(config.shop_name))
    if config.demo:
        text += "\n\n" + t(lang, "demo")
    await bot.send_message(user_id, text,
                           reply_markup=kb.main_menu(lang, has_panel(user_id, config)))


@router.message(Command("language"))
@router.message(F.text.in_(every("btn_lang")))
async def ask_language(message: Message, state: FSMContext):
    await state.clear()
    await message.answer(CHOOSE_LANG, reply_markup=kb.languages())


@router.callback_query(Lang.filter())
async def set_language(cb: CallbackQuery, callback_data: Lang, state: FSMContext, db, config):
    if callback_data.code in LANGS:
        await state.clear()
        db.set_lang(cb.from_user.id, callback_data.code)
        await greet(cb.bot, cb.from_user.id, config, callback_data.code)
    await cb.answer()


@router.message(F.text.in_(every("btn_cancel")))
async def cancel(message: Message, state: FSMContext, config, lang):
    await state.clear()
    await message.answer(t(lang, "cancelled"),
                         reply_markup=kb.main_menu(lang, has_panel(message.from_user.id, config)))


@router.message(F.text.in_(every("btn_menu")))
async def menu(message: Message, state: FSMContext, db, lang):
    await state.clear()
    await message.answer(t(lang, "choose_category"),
                         reply_markup=kb.categories(db.categories(), lang))


@router.callback_query(Cat.filter())
async def open_category(cb: CallbackQuery, callback_data: Cat, db, config, lang):
    if callback_data.id == 0:
        await views.show(cb, t(lang, "choose_category"), kb.categories(db.categories(), lang))
    else:
        rows = db.products(callback_data.id)
        text = t(lang, "choose_product" if rows else "empty_category")
        await views.show(cb, text, kb.products(rows, lang, config.currency))
    await cb.answer()


@router.callback_query(Item.filter())
async def open_product(cb: CallbackQuery, callback_data: Item, db, config, lang):
    row = db.product(callback_data.id)
    if not row or not row["available"]:
        await cb.answer(t(lang, "unavailable"), show_alert=True)
        return
    if callback_data.delta in (1, -1):
        qty = db.change_qty(cb.from_user.id, row["id"], callback_data.delta)
    else:
        qty = db.cart_qty(cb.from_user.id, row["id"])
    text = f"<b>{views.escape(kb.name(row, lang))}</b>\n{money(row['price'], config.currency)}"
    if qty:
        text += "\n\n" + t(lang, "in_cart", qty=qty)
    await views.show(cb, text, kb.product(row, qty, lang))
    await cb.answer()


@router.message(F.text.in_(every("btn_cart")))
async def cart(message: Message, state: FSMContext, db, config, lang):
    await state.clear()
    items = db.cart(message.from_user.id)
    if items:
        await message.answer(views.cart_text(items, lang, config.currency),
                             reply_markup=kb.cart(items, lang))
    else:
        await message.answer(t(lang, "cart_empty"))


async def show_cart(cb, db, config, lang):
    items = db.cart(cb.from_user.id)
    if items:
        await views.show(cb, views.cart_text(items, lang, config.currency), kb.cart(items, lang))
    else:
        await views.show(cb, t(lang, "cart_empty"))


@router.callback_query(Cart.filter(F.do.in_({"show", "inc", "dec", "clear"})))
async def edit_cart(cb: CallbackQuery, callback_data: Cart, db, config, lang):
    if callback_data.do == "clear":
        db.clear_cart(cb.from_user.id)
    elif callback_data.do in ("inc", "dec"):
        row = db.product(callback_data.id)
        if row and row["available"]:
            db.change_qty(cb.from_user.id, row["id"], 1 if callback_data.do == "inc" else -1)
    await show_cart(cb, db, config, lang)
    await cb.answer()


@router.callback_query(Cart.filter(F.do == "checkout"))
async def checkout(cb: CallbackQuery, state: FSMContext, db, config, lang):
    if not db.cart(cb.from_user.id):
        await show_cart(cb, db, config, lang)
    else:
        await state.set_state(Checkout.name)
        await cb.bot.send_message(cb.from_user.id, t(lang, "ask_name"), reply_markup=kb.cancel(lang))
    await cb.answer()


@router.message(Checkout.name)
async def got_name(message: Message, state: FSMContext, lang):
    text = clean_text(message, 80)
    if not text:
        await message.answer(t(lang, "bad_text", max=80))
        return
    await state.update_data(name=text)
    await state.set_state(Checkout.phone)
    await message.answer(t(lang, "ask_phone"), reply_markup=kb.cancel(lang, phone=True))


@router.message(Checkout.phone)
async def got_phone(message: Message, state: FSMContext, lang):
    phone = parse_phone(message.contact.phone_number if message.contact else message.text)
    if not phone:
        await message.answer(t(lang, "bad_phone"))
        return
    await state.update_data(phone=phone)
    await state.set_state(Checkout.address)
    await message.answer(t(lang, "ask_address"), reply_markup=kb.cancel(lang))


@router.message(Checkout.address)
async def got_address(message: Message, state: FSMContext, lang):
    text = clean_text(message, 300)
    if not text:
        await message.answer(t(lang, "bad_text", max=300))
        return
    await state.update_data(address=text)
    await state.set_state(Checkout.note)
    await message.answer(t(lang, "ask_note"), reply_markup=kb.cancel(lang, skip=True))


@router.message(Checkout.note)
async def got_note(message: Message, state: FSMContext, db, config, lang):
    text = clean_text(message, 300)
    if not text:
        await message.answer(t(lang, "bad_text", max=300))
        return
    data = await state.update_data(note="" if text in every("btn_skip") else text)
    items = db.cart(message.from_user.id)
    menu_kb = kb.main_menu(lang, has_panel(message.from_user.id, config))
    if not items:
        await state.clear()
        await message.answer(t(lang, "cart_empty"), reply_markup=menu_kb)
        return
    await state.set_state(Checkout.confirm)
    await message.answer(t(lang, "check_order"), reply_markup=menu_kb)
    await message.answer(
        f"{views.cart_text(items, lang, config.currency)}\n\n{views.details_text(data, lang)}",
        reply_markup=kb.confirm(lang, views.cart_total(items)))


@router.callback_query(Cart.filter(F.do == "abort"))
async def abort(cb: CallbackQuery, state: FSMContext, lang):
    await state.clear()
    await views.show(cb, t(lang, "cancelled"))
    await cb.answer()


@router.callback_query(Cart.filter(F.do == "place"))
async def place(cb: CallbackQuery, callback_data: Cart, state: FSMContext, db, config, lang):
    if await state.get_state() != Checkout.confirm.state:
        await cb.answer(t(lang, "stale"), show_alert=True)
        return
    data = await state.get_data()
    await state.clear()
    order_id = db.place_order(cb.from_user.id, data["name"], data["phone"], data["address"],
                              data["note"], callback_data.id)
    if order_id is None:
        await cb.answer(t(lang, "cart_changed"), show_alert=True)
        await show_cart(cb, db, config, lang)
        return
    await views.show(cb, t(lang, "order_sent", id=order_id))
    await cb.answer()
    await notify_admins(cb.bot, db, config, order_id, cb.from_user.id)


async def notify_admins(bot, db, config, order_id, customer_id):
    order, items = db.order(order_id), db.order_items(order_id)
    receivers = {customer_id} if config.demo else config.admins
    for user_id in receivers:
        lang = db.get_lang(user_id) or "en"
        try:
            await bot.send_message(
                user_id, "🔔 " + views.order_text(order, items, lang, config.currency),
                reply_markup=kb.order_actions(order, lang))
        except TelegramAPIError as e:
            log.warning("order %s: could not notify admin %s: %s", order_id, user_id, e)


@router.message(F.text.in_(every("btn_orders")))
async def my_orders(message: Message, state: FSMContext, db, config, lang):
    await state.clear()
    orders = db.orders(owner=message.from_user.id, limit=5)
    blocks = [
        f"<b>#{o['id']}</b> · {t(lang, 'st_' + o['status'])}\n"
        f"{views.items_text(db.order_items(o['id']), lang, config.currency)}\n"
        f"{t(lang, 'total')}: {money(o['total'], config.currency)}" for o in orders]
    await message.answer("\n\n".join(blocks) or t(lang, "no_orders"))


@router.message(F.text.in_(every("btn_contact")))
async def contact(message: Message, state: FSMContext, config, lang):
    await state.clear()
    await message.answer(t(lang, "contact", contact=views.escape(config.contact or "-")))


@router.message()
async def fallback(message: Message, config, lang):
    await message.answer(t(lang, "main_menu"),
                         reply_markup=kb.main_menu(lang, has_panel(message.from_user.id, config)))


@router.callback_query()
async def stale(cb: CallbackQuery, lang):
    await cb.answer(t(lang, "stale"), show_alert=True)
