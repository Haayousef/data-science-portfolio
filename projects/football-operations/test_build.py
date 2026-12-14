import unittest
from collections import Counter
from build import fixtures, mart

class FixtureTests(unittest.TestCase):
    def test_schedule_and_mart_grain(self):
        raw = fixtures()
        rows = mart(raw)
        self.assertEqual(len(raw), 56)
        self.assertEqual(len(rows), 112)
        self.assertTrue(all(n == 1 for n in Counter((r[2],r[3]) for r in raw).values()))
        self.assertTrue(all(n == 2 for n in Counter(r['fixture_id'] for r in rows).values()))
        self.assertEqual(len({(r['team'],r['match_date']) for r in rows}), len(rows))

    def test_boundary_days_and_points(self):
        rows = mart([(1,'2025-08-01','A','B',0,0),(2,'2025-08-12','C','A',1,0),
                     (3,'2025-08-15','A','C',2,0),(4,'2025-08-16','D','A',1,2)])
        a = [r for r in rows if r['team']=='A']
        self.assertEqual([r['rest_days'] for r in a], [None,11,3,1])
        self.assertEqual([r['prior_14'] for r in a], [0,1,2,2])
        self.assertEqual([r['points'] for r in a], [1,0,3,3])

    def test_first_fixture_not_short_rest(self):
        rows = mart(fixtures())
        self.assertEqual(sum(r['rest_days'] is None for r in rows),8)
        self.assertTrue(all(r['rest_days'] is None or r['rest_days'] > 0 for r in rows))

if __name__=='__main__':
    unittest.main()
