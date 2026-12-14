import unittest
from analyze import analyze, generate


def row(uid, arm, sales, attributed=0, spend=0):
    return dict(user_id=uid, arm=arm, sales_pence=sales,
                attributed_pence=attributed, spend_pence=spend)


class HoldoutTests(unittest.TestCase):
    def test_attribution_is_not_incrementality(self):
        data = [row(1, "ads", 3000, 3000, 500), row(2, "ads", 1000, 0, 500),
                row(3, "holdout", 1000), row(4, "holdout", 1000)]
        out = analyze(data)
        self.assertEqual(out["attributed_roas"], 3)
        self.assertEqual(out["incremental_roas"], 2)
        self.assertEqual(out["incremental_contribution_gbp"], -2)
        self.assertLess(out["incremental_roas_ci95"][0], out["incremental_roas"])

    def test_duplicate_rejected(self):
        with self.assertRaisesRegex(ValueError, "unique"):
            analyze([row(1, "ads", 0), row(1, "holdout", 0)])

    def test_holdout_spend_rejected(self):
        with self.assertRaisesRegex(ValueError, "contamination"):
            analyze([row(1, "holdout", 0, spend=1)])

    def test_reproducible_summary(self):
        out = analyze(generate())
        self.assertEqual((out["ads_users"], out["holdout_users"]), (6000, 6000))
        self.assertAlmostEqual(out["incremental_revenue_gbp"], 2199)
        self.assertGreater(out["attributed_roas"], out["break_even_roas"])
        self.assertLess(out["incremental_roas_ci95"][1], out["break_even_roas"])


if __name__ == "__main__":
    unittest.main()
