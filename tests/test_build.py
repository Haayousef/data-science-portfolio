import sqlite3
import unittest
from scripts.build import DDL, QUERY, build


class RetailTests(unittest.TestCase):
    def test_order_grain(self):
        with sqlite3.connect(":memory:") as db:
            db.executescript(DDL)
            db.execute("INSERT INTO orders VALUES (1, '2025-01-01', 3, 'North', 'Online')")
            db.executemany("INSERT INTO order_lines VALUES (?, ?, ?, ?)", [(1, 1, 2, 300), (1, 2, 1, 400)])
            self.assertEqual([(1, '2025-01-01', 3, 'North', 'Online', 1000)], list(db.execute(QUERY)))

    def test_deterministic_complete(self):
        rows = build()
        self.assertEqual(rows, build())
        self.assertEqual(len(rows), 12 * 3 * 2)
        self.assertEqual(len({tuple(r[:3]) for r in rows}), len(rows))
        self.assertTrue(all(0 < len(r[5]) <= r[4] and r[3] > 0 for r in rows))

    def test_customers_repeat_across_segments(self):
        rows = build()
        self.assertGreater(sum(len(r[5]) for r in rows), len({c for r in rows for c in r[5]}))
        self.assertTrue(500 < len({c for r in rows for c in r[5]}) <= 550)
