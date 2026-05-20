"""Generate the bundled SQLite inventory database (shirthappens.db).

This replaces the original MySQL setup (reference/schema_mysql.sql) so the app
is fully self-contained: no server, no credentials, deploys anywhere.

Run:  python build_db.py
The data is seeded, so the database is reproducible.
"""
from __future__ import annotations

import os
import random
import sqlite3

HERE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(HERE, "shirthappens.db")

BRANDS = ["Marimekko", "Makia", "Finlayson", "Halti", "Dressman"]
COLORS = ["Red", "Blue", "Black", "White", "Green", "Yellow"]
SIZES = ["XS", "S", "M", "L", "XL"]

SCHEMA = """
CREATE TABLE t_shirts (
    t_shirt_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    brand          TEXT NOT NULL CHECK (brand IN ('Marimekko','Makia','Finlayson','Halti','Dressman')),
    color          TEXT NOT NULL CHECK (color IN ('Red','Blue','Black','White','Green','Yellow')),
    size           TEXT NOT NULL CHECK (size IN ('XS','S','M','L','XL')),
    price          INTEGER CHECK (price BETWEEN 10 AND 50),
    stock_quantity INTEGER NOT NULL,
    UNIQUE (brand, color, size)
);

CREATE TABLE discounts (
    discount_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    t_shirt_id   INTEGER NOT NULL,
    pct_discount REAL CHECK (pct_discount BETWEEN 0 AND 100),
    FOREIGN KEY (t_shirt_id) REFERENCES t_shirts(t_shirt_id)
);
"""


def build(seed: int = 42, n_shirts: int = 100) -> str:
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    try:
        conn.executescript(SCHEMA)

        random.seed(seed)
        seen: set[tuple[str, str, str]] = set()
        rows = []
        # 5 brands x 6 colors x 5 sizes = 150 unique combos, so n_shirts<=150.
        while len(rows) < n_shirts:
            combo = (random.choice(BRANDS), random.choice(COLORS), random.choice(SIZES))
            if combo in seen:
                continue
            seen.add(combo)
            price = random.randint(10, 50)
            stock = random.randint(10, 100)
            rows.append((*combo, price, stock))

        conn.executemany(
            "INSERT INTO t_shirts (brand, color, size, price, stock_quantity) "
            "VALUES (?, ?, ?, ?, ?)",
            rows,
        )

        discounts = list(
            zip(range(1, 11), [10, 15, 20, 5, 25, 10, 30, 35, 40, 45])
        )
        conn.executemany(
            "INSERT INTO discounts (t_shirt_id, pct_discount) VALUES (?, ?)",
            discounts,
        )
        conn.commit()
    finally:
        conn.close()

    print(f"Built {DB_PATH} with {len(rows)} shirts and {len(discounts)} discounts.")
    return DB_PATH


if __name__ == "__main__":
    build()
