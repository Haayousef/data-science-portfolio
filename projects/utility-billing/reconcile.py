"""Reconcile synthetic electricity invoices to meter-based expected charges."""
import csv
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parent
TOLERANCE_PENCE = 100
QUERY = """
WITH expected AS (
    SELECT account, period, kwh * tariff_pence + standing_pence AS expected_pence
    FROM meter
), billed AS (
    SELECT account, period, COUNT(*) AS invoice_count, SUM(billed_pence) AS billed_pence
    FROM invoice GROUP BY account, period
), keys AS (
    SELECT account, period FROM expected UNION SELECT account, period FROM billed
), joined AS (
    SELECT k.account, k.period, e.expected_pence, b.billed_pence,
        COALESCE(b.invoice_count, 0) AS invoice_count,
        CASE WHEN b.invoice_count = 1 THEN b.billed_pence - e.expected_pence END AS variance_pence
    FROM keys k LEFT JOIN expected e USING (account, period)
    LEFT JOIN billed b USING (account, period)
), classified AS (
    SELECT *,
        CASE WHEN invoice_count > 1 THEN 'Review multiple invoices'
             WHEN expected_pence IS NULL THEN 'Missing meter record'
             WHEN invoice_count = 0 THEN 'Missing invoice'
             WHEN variance_pence > :tolerance THEN 'Billed above expected'
             WHEN variance_pence < -:tolerance THEN 'Billed below expected'
             ELSE 'Within tolerance' END AS status
    FROM joined
)
SELECT *, CASE WHEN status = 'Within tolerance' THEN 'Pass'
               WHEN invoice_count != 1 OR expected_pence IS NULL THEN 'P1: Data review'
               ELSE 'P2: Amount review' END AS priority
FROM classified
ORDER BY CASE WHEN invoice_count != 1 OR expected_pence IS NULL THEN 1
              WHEN status != 'Within tolerance' THEN 2 ELSE 3 END,
         ABS(variance_pence) DESC, account, period
"""


def reconcile(path=ROOT / "data"):
    with sqlite3.connect(":memory:") as conn:
        conn.row_factory = sqlite3.Row
        conn.executescript("""
            CREATE TABLE meter(account TEXT, period TEXT,
               kwh INTEGER NOT NULL CHECK(kwh >= 0),
               tariff_pence INTEGER NOT NULL CHECK(tariff_pence >= 0),
               standing_pence INTEGER NOT NULL CHECK(standing_pence >= 0),
               PRIMARY KEY(account, period));
            CREATE TABLE invoice(invoice_id TEXT PRIMARY KEY, account TEXT, period TEXT,
               billed_pence INTEGER NOT NULL CHECK(billed_pence >= 0));
        """)
        for source, target, columns in [
            ("meters.csv", "meter", ("account", "period", "kwh", "tariff_pence", "standing_pence")),
            ("invoices.csv", "invoice", ("invoice_id", "account", "period", "billed_pence")),
        ]:
            with (path / source).open(newline="", encoding="utf-8") as file:
                rows = csv.DictReader(file)
                if rows.fieldnames != list(columns):
                    raise ValueError(f"Unexpected columns in {source}: {rows.fieldnames}")
                conn.executemany(
                    f"INSERT INTO {target} VALUES ({','.join('?' for _ in columns)})",
                    (tuple(row[c] for c in columns) for row in rows),
                )
        return [dict(row) for row in conn.execute(QUERY, {"tolerance": TOLERANCE_PENCE})]


if __name__ == "__main__":
    rows = reconcile()
    with (ROOT / "data" / "reconciliation.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"Reconciled {len(rows)} account-periods; {sum(r['priority'] != 'Pass' for r in rows)} need review.")
