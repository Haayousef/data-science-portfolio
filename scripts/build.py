"""Build a small, deterministic analytics mart and export dashboard data."""
import csv
import json
import random
import sqlite3
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHANNELS = ("Online", "Store")
REGIONS = ("North", "Midlands", "South")

DDL = """
CREATE TABLE orders (
  order_id INTEGER PRIMARY KEY, ordered_on TEXT NOT NULL,
  customer_id INTEGER NOT NULL, region TEXT NOT NULL, channel TEXT NOT NULL
);
CREATE TABLE order_lines (
  order_id INTEGER NOT NULL REFERENCES orders(order_id),
  line_no INTEGER NOT NULL, quantity INTEGER NOT NULL CHECK(quantity > 0),
  unit_price_pence INTEGER NOT NULL CHECK(unit_price_pence >= 0),
  PRIMARY KEY(order_id, line_no)
);
CREATE VIEW order_totals AS
SELECT o.order_id, o.ordered_on, o.customer_id, o.region, o.channel,
       SUM(l.quantity * l.unit_price_pence) AS sales_pence
FROM orders o JOIN order_lines l ON l.order_id = o.order_id
GROUP BY o.order_id, o.ordered_on, o.customer_id, o.region, o.channel;
"""
QUERY = """
SELECT order_id, ordered_on, customer_id, region, channel, sales_pence
FROM order_totals ORDER BY order_id;
"""


def make_orders(db):
    rng = random.Random(72)
    start = date(2025, 1, 1)
    for day in range(365):
        current = start + timedelta(days=day)
        for _ in range(rng.randint(6, 12) + (3 if current.month >= 10 else 0)):
            customer = rng.randint(1, 550)
            region = REGIONS[customer % len(REGIONS)]
            channel = rng.choices(CHANNELS, weights=(3, 2))[0]
            oid = db.execute(
                "INSERT INTO orders VALUES (NULL, ?, ?, ?, ?)",
                (current.isoformat(), customer, region, channel),
            ).lastrowid
            for n in range(1, rng.randint(1, 4) + 1):
                db.execute(
                    "INSERT INTO order_lines VALUES (?, ?, ?, ?)",
                    (oid, n, rng.randint(1, 3), rng.choice((499, 799, 1299, 2199, 3499, 5799))),
                )


def build():
    with sqlite3.connect(":memory:") as db:
        db.execute("PRAGMA foreign_keys = ON")
        db.executescript(DDL)
        make_orders(db)
        orders = list(db.execute(QUERY))
        control = db.execute("SELECT SUM(quantity * unit_price_pence) FROM order_lines").fetchone()[0]
    if sum(r[5] for r in orders) != control:
        raise ValueError("Order totals fail to reconcile to line items")
    cohorts = defaultdict(lambda: [0, 0, set()])
    for _, ordered_on, customer_id, region, channel, sales in orders:
        summary = cohorts[ordered_on[:7], region, channel]
        summary[0] += sales
        summary[1] += 1
        summary[2].add(customer_id)
    return [[*key, val[0], val[1], sorted(val[2])] for key, val in sorted(cohorts.items())]


if __name__ == "__main__":
    rows = build()
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "retail.js").write_text(
        "const RETAIL = " + json.dumps(rows, separators=(",", ":")) + ";\n", encoding="utf-8"
    )
    with (ROOT / "data" / "monthly_sales.csv").open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(("month", "region", "channel", "sales_pence", "orders", "distinct_customers"))
        writer.writerows([*r[:5], len(r[5])] for r in rows)
    print(f"Built {len(rows)} monthly segments from {sum(r[4] for r in rows):,} synthetic orders.")
