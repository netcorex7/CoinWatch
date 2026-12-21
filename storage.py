import sqlite3
from pathlib import Path

DB = Path(__file__).resolve().parent / "coinwatch.db"


def _conn():
    c = sqlite3.connect(DB)
    c.execute("""CREATE TABLE IF NOT EXISTS offers (
        key TEXT PRIMARY KEY, title TEXT, shop TEXT, price INTEGER,
        in_stock INTEGER, url TEXT, updated_at TEXT DEFAULT CURRENT_TIMESTAMP)""")
    return c


def diff_and_save(offers, change_pct):
    events = []
    with _conn() as c:
        for o in offers:
            row = c.execute("SELECT price, in_stock FROM offers WHERE key=?",
                            (o["key"],)).fetchone()
            if row is None:
                events.append(("NEW", o, None))
            else:
                old_price, old_stock = row
                if not old_stock and o["in_stock"]:
                    events.append(("BACK_IN_STOCK", o, old_price))
                elif old_stock and not o["in_stock"]:
                    events.append(("OUT_OF_STOCK", o, old_price))
                elif old_price and abs(o["price"] - old_price) / old_price * 100 >= change_pct:
                    events.append(("PRICE_CHANGE", o, old_price))
            c.execute("""INSERT OR REPLACE INTO offers
                (key, title, shop, price, in_stock, url, updated_at)
                VALUES (?,?,?,?,?,?,CURRENT_TIMESTAMP)""",
                (o["key"], o["title"], o["shop"], o["price"], int(o["in_stock"]), o["url"]))
    return events
