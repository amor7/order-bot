import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY,
    lang TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS categories (
    id INTEGER PRIMARY KEY,
    name_fa TEXT NOT NULL, name_tr TEXT NOT NULL, name_en TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY,
    category_id INTEGER NOT NULL REFERENCES categories(id),
    name_fa TEXT NOT NULL, name_tr TEXT NOT NULL, name_en TEXT NOT NULL,
    price INTEGER NOT NULL CHECK (price > 0),
    available INTEGER NOT NULL DEFAULT 1,
    deleted INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS cart (
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL REFERENCES products(id),
    qty INTEGER NOT NULL CHECK (qty > 0),
    PRIMARY KEY (user_id, product_id)
);
CREATE TABLE IF NOT EXISTS orders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    address TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    total INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'new',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
CREATE TABLE IF NOT EXISTS order_items (
    order_id INTEGER NOT NULL REFERENCES orders(id),
    name_fa TEXT NOT NULL, name_tr TEXT NOT NULL, name_en TEXT NOT NULL,
    price INTEGER NOT NULL,
    qty INTEGER NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id);
"""

MENU = [
    (("نوشیدنی گرم", "Sıcak İçecekler", "Hot drinks"), [
        ("چای", "Çay", "Tea", 40),
        ("قهوه ترک", "Türk Kahvesi", "Turkish coffee", 90),
        ("لاته", "Latte", "Latte", 130),
    ]),
    (("نوشیدنی سرد", "Soğuk İçecekler", "Cold drinks"), [
        ("لیموناد", "Limonata", "Lemonade", 95),
        ("آیس لاته", "Buzlu Latte", "Iced latte", 140),
    ]),
    (("شیرینی و دسر", "Tatlılar", "Desserts"), [
        ("باقلوا", "Baklava", "Baklava", 180),
        ("چیزکیک", "Cheesecake", "Cheesecake", 190),
        ("سوتلاچ", "Sütlaç", "Rice pudding", 120),
    ]),
]

# allowed status changes
FLOW = {
    "new": ("confirmed", "cancelled"),
    "confirmed": ("delivered", "cancelled"),
    "delivered": (),
    "cancelled": (),
}

MAX_QTY = 50


class Database:
    def __init__(self, path: str):
        if path != ":memory:":
            Path(path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)
        self._seed()

    def _seed(self):
        if self._one("SELECT 1 FROM categories"):
            return
        with self.conn:
            for names, products in MENU:
                cur = self.conn.execute(
                    "INSERT INTO categories (name_fa, name_tr, name_en) VALUES (?, ?, ?)", names)
                self.conn.executemany(
                    "INSERT INTO products (category_id, name_fa, name_tr, name_en, price) "
                    "VALUES (?, ?, ?, ?, ?)",
                    [(cur.lastrowid, *p) for p in products])

    def _all(self, sql, args=()):
        return self.conn.execute(sql, args).fetchall()

    def _one(self, sql, args=()):
        return self.conn.execute(sql, args).fetchone()

    def _write(self, sql, args=()):
        with self.conn:
            return self.conn.execute(sql, args)

    # users

    def get_lang(self, user_id):
        row = self._one("SELECT lang FROM users WHERE id = ?", (user_id,))
        return row["lang"] if row else None

    def set_lang(self, user_id, lang):
        self._write("INSERT INTO users (id, lang) VALUES (?, ?) "
                    "ON CONFLICT(id) DO UPDATE SET lang = excluded.lang", (user_id, lang))

    # menu

    def categories(self):
        return self._all("SELECT * FROM categories ORDER BY id")

    def products(self, category_id=None, only_available=True):
        sql = "SELECT * FROM products WHERE deleted = 0"
        args = []
        if category_id is not None:
            sql += " AND category_id = ?"
            args.append(category_id)
        if only_available:
            sql += " AND available = 1"
        return self._all(sql + " ORDER BY category_id, id", args)

    def product(self, product_id):
        return self._one("SELECT * FROM products WHERE id = ? AND deleted = 0", (product_id,))

    def add_product(self, category_id, fa, tr, en, price):
        return self._write(
            "INSERT INTO products (category_id, name_fa, name_tr, name_en, price) "
            "VALUES (?, ?, ?, ?, ?)", (category_id, fa, tr, en, price)).lastrowid

    def set_price(self, product_id, price):
        self._write("UPDATE products SET price = ? WHERE id = ?", (price, product_id))

    def toggle_product(self, product_id):
        self._write("UPDATE products SET available = 1 - available WHERE id = ?", (product_id,))

    def delete_product(self, product_id):
        with self.conn:
            self.conn.execute("DELETE FROM cart WHERE product_id = ?", (product_id,))
            self.conn.execute("UPDATE products SET deleted = 1 WHERE id = ?", (product_id,))

    # cart

    def cart(self, user_id):
        return self._all(
            "SELECT p.*, c.qty FROM cart c JOIN products p ON p.id = c.product_id "
            "WHERE c.user_id = ? AND p.available = 1 AND p.deleted = 0 ORDER BY p.id", (user_id,))

    def cart_qty(self, user_id, product_id):
        row = self._one("SELECT qty FROM cart WHERE user_id = ? AND product_id = ?",
                        (user_id, product_id))
        return row["qty"] if row else 0

    def change_qty(self, user_id, product_id, delta):
        qty = max(0, min(MAX_QTY, self.cart_qty(user_id, product_id) + delta))
        if qty:
            self._write("INSERT INTO cart (user_id, product_id, qty) VALUES (?, ?, ?) "
                        "ON CONFLICT(user_id, product_id) DO UPDATE SET qty = excluded.qty",
                        (user_id, product_id, qty))
        else:
            self._write("DELETE FROM cart WHERE user_id = ? AND product_id = ?",
                        (user_id, product_id))
        return qty

    def clear_cart(self, user_id):
        self._write("DELETE FROM cart WHERE user_id = ?", (user_id,))

    # orders

    def place_order(self, user_id, name, phone, address, note, expected_total):
        """Return the order id, or None if the cart is empty or its total has changed."""
        items = self.cart(user_id)
        total = sum(i["price"] * i["qty"] for i in items)
        if not items or total != expected_total:
            return None
        with self.conn:
            order_id = self.conn.execute(
                "INSERT INTO orders (user_id, name, phone, address, note, total) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (user_id, name, phone, address, note, total)).lastrowid
            self.conn.executemany(
                "INSERT INTO order_items (order_id, name_fa, name_tr, name_en, price, qty) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                [(order_id, i["name_fa"], i["name_tr"], i["name_en"], i["price"], i["qty"])
                 for i in items])
            self.conn.execute("DELETE FROM cart WHERE user_id = ?", (user_id,))
        return order_id

    def order(self, order_id, owner=None):
        return self._one("SELECT * FROM orders WHERE id = ? AND (? IS NULL OR user_id = ?)",
                         (order_id, owner, owner))

    def order_items(self, order_id):
        return self._all("SELECT * FROM order_items WHERE order_id = ?", (order_id,))

    def orders(self, status=None, owner=None, limit=10):
        return self._all(
            "SELECT * FROM orders WHERE (? IS NULL OR status = ?) AND (? IS NULL OR user_id = ?) "
            "ORDER BY id DESC LIMIT ?", (status, status, owner, owner, limit))

    def set_status(self, order_id, status, owner=None):
        order = self.order(order_id, owner)
        if not order or status not in FLOW[order["status"]]:
            return False
        self._write("UPDATE orders SET status = ? WHERE id = ?", (status, order_id))
        return True

    def stats(self, owner=None):
        def summary(where):
            return self._one(
                "SELECT COUNT(*) AS n, COALESCE(SUM(total), 0) AS total FROM orders "
                f"WHERE status != 'cancelled' AND (? IS NULL OR user_id = ?) {where}",
                (owner, owner))

        top = self._all(
            "SELECT i.name_fa, i.name_tr, i.name_en, SUM(i.qty) AS qty FROM order_items i "
            "JOIN orders o ON o.id = i.order_id "
            "WHERE o.status != 'cancelled' AND (? IS NULL OR o.user_id = ?) "
            "GROUP BY i.name_en ORDER BY qty DESC LIMIT 3", (owner, owner))
        return (summary("AND created_at >= datetime('now', '-1 day')"),
                summary("AND created_at >= datetime('now', '-30 days')"), top)
