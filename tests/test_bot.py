from string import Formatter

import pytest
from aiogram.methods import SendDocument

from conftest import ADMIN, ALICE, BOB, alerts, buttons, texts
from shopbot.handlers.common import parse_phone, parse_price
from shopbot.keyboards import Adm, Cart, Cat, Item, Lang, Status
from shopbot.texts import TEXTS, t


async def fill_checkout(c, user, note="No sugar"):
    await c.tap(user, Lang(code="en"))
    await c.tap(user, Item(id=1, delta=1))
    await c.tap(user, Item(id=1, delta=1))
    await c.tap(user, Item(id=6, delta=1))
    await c.tap(user, Cart(do="checkout"))
    await c.say(user, "Ali <b>")
    await c.say(user, phone="+905551234567")
    await c.say(user, "Istanbul & Kadikoy")
    return await c.say(user, note)


async def order(c, user):
    calls = await fill_checkout(c, user)
    place = next(b for b in buttons(calls) if b.startswith("cart:place"))
    return place, await c.tap(user, place)


def test_translations_are_complete():
    for key, values in TEXTS.items():
        assert len(values) == 3 and all(values), key
        fields = [{f for _, f, _, _ in Formatter().parse(v) if f} for v in values]
        assert fields[0] == fields[1] == fields[2], key


@pytest.mark.parametrize("raw,expected", [
    ("+90 555 123 45 67", "+905551234567"), ("۰۹۱۲۳۴۵۶۷۸۹", "09123456789"),
    ("(0555) 123-4567", "05551234567"), ("hello", None), ("123", None), ("+", None), (None, None)])
def test_parse_phone(raw, expected):
    assert parse_phone(raw) == expected


@pytest.mark.parametrize("raw,expected", [
    ("120", 120), ("۱۲۰", 120), ("0", None), ("-5", None), ("1.5", None),
    ("9" * 5000, None), ("", None), (None, None)])
def test_parse_price(raw, expected):
    assert parse_price(raw) == expected


async def test_first_start_asks_language_then_greets(client):
    calls = await client.say(ALICE, "/start")
    assert "lang:fa" in buttons(calls)
    calls = await client.tap(ALICE, Lang(code="tr"))
    assert "Test &lt;Shop&gt; hoş geldiniz" in texts(calls)
    assert "Test" in texts(await client.say(ALICE, "/start"))


async def test_browse_menu_in_each_language(client):
    for lang, word in (("fa", "چای"), ("tr", "Çay"), ("en", "Tea")):
        await client.tap(ALICE, Lang(code=lang))
        await client.say(ALICE, t(lang, "btn_menu"))
        assert "item:1:0" in buttons(await client.tap(ALICE, Cat(id=1)))
        assert word in texts(await client.tap(ALICE, Item(id=1)))


async def test_full_order(client):
    calls = await fill_checkout(client, ALICE)
    assert "Total: 260 TL" in texts(calls)
    assert "Ali &lt;b&gt;" in texts(calls) and "Istanbul &amp; Kadikoy" in texts(calls)
    calls = await client.tap(ALICE, "cart:place:260")
    assert "Order #1" in texts(calls, ALICE)
    assert "#1" in texts(calls, ADMIN) and "+905551234567" in texts(calls, ADMIN)
    assert client.db.cart(ALICE) == []
    assert "#1" in texts(await client.say(ALICE, t("en", "btn_orders")))


async def test_confirm_twice_makes_one_order(client):
    place, _ = await order(client, ALICE)
    assert alerts(await client.tap(ALICE, place))
    assert len(client.db.orders()) == 1


async def test_price_change_before_confirm_is_caught(client):
    await fill_checkout(client, ALICE)
    client.db.set_price(1, 500)
    calls = await client.tap(ALICE, "cart:place:260")
    assert alerts(calls) == [t("en", "cart_changed")]
    assert client.db.orders() == [] and client.db.cart(ALICE)


async def test_skip_note_and_bad_phone(client):
    await client.tap(ALICE, Item(id=1, delta=1))
    await client.tap(ALICE, Cart(do="checkout"))
    await client.say(ALICE, "Ali")
    assert t("en", "bad_phone") in texts(await client.say(ALICE, "abc"))
    await client.say(ALICE, "05551234567")
    await client.say(ALICE, "Street 1")
    calls = await client.say(ALICE, t("en", "btn_skip"))
    assert "Note:" not in texts(calls)
    await client.tap(ALICE, "cart:place:40")
    assert client.db.order(1)["note"] == ""


async def test_cancel_and_menu_buttons_leave_checkout(client):
    for text in (t("en", "btn_cancel"), t("en", "btn_menu")):
        await client.tap(ALICE, Item(id=1, delta=1))
        await client.tap(ALICE, Cart(do="checkout"))
        await client.say(ALICE, text)
        assert t("en", "ask_phone") not in texts(await client.say(ALICE, "Ali"))


async def test_cart_limits(client):
    await client.tap(ALICE, Item(id=1, delta=-1))
    assert client.db.cart_qty(ALICE, 1) == 0
    for _ in range(60):
        await client.tap(ALICE, Item(id=1, delta=1))
    assert client.db.cart_qty(ALICE, 1) == 50
    await client.tap(ALICE, Cart(do="clear"))
    assert t("en", "cart_empty") in texts(await client.say(ALICE, t("en", "btn_cart")))


async def test_hidden_product_cannot_be_ordered(client):
    await client.tap(ALICE, Item(id=1, delta=1))
    await client.tap(ADMIN, Adm(do="toggle", id=1))
    assert client.db.cart(ALICE) == []
    assert alerts(await client.tap(ALICE, Item(id=1, delta=1)))


async def test_customers_have_no_admin_access(client):
    await order(client, ALICE)
    assert t("en", "admin_title") not in texts(await client.say(BOB, "/admin"))
    for data in (Adm(do="order", id=1), Adm(do="export"), Adm(do="delete_yes", id=1),
                 Status(id=1, to="cancelled")):
        assert alerts(await client.tap(BOB, data)) == [t("en", "stale")]
    assert client.db.order(1)["status"] == "new" and client.db.product(1)


async def test_status_flow_notifies_customer(client):
    await order(client, ALICE)
    calls = await client.tap(ADMIN, Status(id=1, to="confirmed"))
    assert "Confirmed" in texts(calls, ALICE)
    calls = await client.tap(ADMIN, Status(id=1, to="new"))
    assert alerts(calls) and not texts(calls, ALICE)
    await client.tap(ADMIN, Status(id=1, to="delivered"))
    assert client.db.order(1)["status"] == "delivered"
    assert alerts(await client.tap(ADMIN, Status(id=1, to="cancelled")))


async def test_admin_adds_and_edits_product(client):
    await client.tap(ADMIN, Adm(do="add"))
    await client.tap(ADMIN, Adm(do="add_to", id=2))
    for text in ("آب", "Su", "Water", "x", "۱۵"):
        await client.say(ADMIN, text)
    row = client.db.products(2)[-1]
    assert (row["name_fa"], row["name_tr"], row["name_en"], row["price"]) == ("آب", "Su", "Water", 15)
    await client.tap(ADMIN, Adm(do="price", id=row["id"]))
    await client.say(ADMIN, "20")
    assert client.db.product(row["id"])["price"] == 20
    await client.tap(ADMIN, Adm(do="delete", id=row["id"]))
    assert client.db.product(row["id"])
    await client.tap(ADMIN, Adm(do="delete_yes", id=row["id"]))
    assert client.db.product(row["id"]) is None


async def test_admin_can_cancel_adding(client):
    await client.tap(ADMIN, Adm(do="add_to", id=2))
    await client.say(ADMIN, t("en", "btn_cancel"))
    before = len(client.db.products())
    for text in ("a", "b", "c", "5"):
        await client.say(ADMIN, text)
    assert len(client.db.products()) == before


async def test_stats_and_export(client):
    await fill_checkout(client, ALICE, note="=HYPERLINK(1)")
    await client.tap(ALICE, "cart:place:260")
    assert "1 orders · 260 TL" in texts(await client.tap(ADMIN, Adm(do="stats")))
    calls = await client.tap(ADMIN, Adm(do="export"))
    data = next(c for c in calls if isinstance(c, SendDocument)).document.data.decode("utf-8-sig")
    assert "Tea x2; Baklava x1" in data and ",'=HYPERLINK(1)," in data


async def test_demo_visitors_only_see_their_own_orders(demo):
    _, calls = await order(demo, ALICE)
    assert not texts(calls, ADMIN) and "🔔" in texts(calls, ALICE)
    assert t("en", "admin_demo") in texts(await demo.say(BOB, "/admin"))
    assert "adm:order:1" not in buttons(await demo.tap(BOB, Adm(do="all")))
    for data in (Adm(do="order", id=1), Status(id=1, to="cancelled")):
        assert alerts(await demo.tap(BOB, data)) == [t("en", "stale")]
    assert alerts(await demo.tap(BOB, Adm(do="export"))) == [t("en", "no_orders")]
    assert "0 orders" in texts(await demo.tap(BOB, Adm(do="stats")))
    await demo.tap(ALICE, Status(id=1, to="confirmed"))
    assert demo.db.order(1)["status"] == "confirmed"


async def test_demo_visitors_cannot_change_the_menu(demo):
    for do in ("add", "add_to", "price", "toggle", "delete", "delete_yes"):
        assert alerts(await demo.tap(BOB, Adm(do=do, id=1))) == [t("en", "read_only")]
    await demo.tap(ADMIN, Adm(do="toggle", id=1))
    assert demo.db.product(1)["available"] == 0


async def test_groups_and_unknown_buttons(client):
    assert await client.say(ALICE, "/start", chat_type="group") == []
    assert alerts(await client.tap(ALICE, "garbage")) == [t("en", "stale")]


async def test_orders_survive_restart(tmp_path):
    from shopbot.db import Database
    path = str(tmp_path / "x" / "shop.db")
    db = Database(path)
    db.change_qty(ALICE, 1, 1)
    assert db.place_order(ALICE, "a", "1234567", "b", "", 40) == 1
    db.conn.close()
    db = Database(path)
    assert db.order(1)["total"] == 40 and len(db.categories()) == 3
