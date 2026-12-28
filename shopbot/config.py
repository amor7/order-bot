import os
from dataclasses import dataclass

from dotenv import load_dotenv


@dataclass(frozen=True)
class Config:
    token: str
    admins: frozenset[int]
    shop_name: str = "Shop"
    currency: str = "TL"
    contact: str = ""
    db_path: str = "data/shop.db"
    demo: bool = False


def load_config() -> Config:
    load_dotenv()
    token = os.getenv("BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit("BOT_TOKEN is not set")
    raw = os.getenv("ADMIN_IDS", "").replace(" ", "")
    try:
        admins = frozenset(int(x) for x in raw.split(",") if x)
    except ValueError:
        raise SystemExit("ADMIN_IDS must be numbers separated by commas")
    if not admins:
        raise SystemExit("ADMIN_IDS is not set")
    return Config(
        token=token,
        admins=admins,
        shop_name=os.getenv("SHOP_NAME") or "Shop",
        currency=os.getenv("CURRENCY") or "TL",
        contact=os.getenv("CONTACT", ""),
        db_path=os.getenv("DB_PATH") or "data/shop.db",
        demo=os.getenv("DEMO", "0").strip().lower() in ("1", "true", "yes"),
    )
