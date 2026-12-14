import csv
import unittest
from pathlib import Path

from reconcile import reconcile


class BillingTest(unittest.TestCase):
    def setUp(self):
        self.rows = reconcile()
        self.by_account = {row["account"]: row for row in self.rows}

    def test_retain_missing_sides_and_duplicate_without_inflating_variance(self):
        self.assertEqual(len(self.by_account), len(self.rows))
        for acct, status in {
            "UNIT-D": "Review multiple invoices",
            "UNIT-E": "Missing invoice",
            "UNIT-H": "Missing meter record",
        }.items():
            row = self.by_account[acct]
            self.assertEqual(row["status"], status)
            self.assertIsNone(row["variance_pence"])

    def test_exceptions_and_tolerance_boundary(self):
        self.assertEqual(self.by_account["UNIT-G"]["variance_pence"], 100)
        self.assertEqual(self.by_account["UNIT-G"]["priority"], "Pass")
        variances = [r["variance_pence"] for r in self.rows if r["priority"] == "P2: Amount review"]
        self.assertEqual(variances, [18100, -5000])
        self.assertEqual(sum(map(abs, variances)), 23100)

    def test_published_csv_matches_pipeline(self):
        with (Path(__file__).parent / "data" / "reconciliation.csv").open(newline="") as f:
            self.assertEqual(list(csv.DictReader(f)), [
                {k: "" if v is None else str(v) for k, v in row.items()} for row in self.rows
            ])


if __name__ == "__main__":
    unittest.main()
