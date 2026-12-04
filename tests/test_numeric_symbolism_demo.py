import unittest

from research.lab.numeric_symbolism_demo import reachable, run


class TestNumericSymbolismSearchSpaceDemo(unittest.TestCase):
    def test_symbolic_palette_reaches_many_targets(self):
        r = reachable([3, 6, 9, 13, 26, 40, 64, 72, 111, 144])
        self.assertEqual(len(r), 381)
        self.assertIn(369, r)
        self.assertIn(432, r)

    def test_focal_examples_are_constructive(self):
        out = run()
        self.assertIsNotNone(out["focal_examples"]["369"])
        self.assertIsNotNone(out["focal_examples"]["432"])

    def test_seeded_null_is_stable(self):
        out = run()
        self.assertEqual(out["null"]["trials"], 200)
        self.assertEqual(out["null"]["seed"], 20261130)
        self.assertAlmostEqual(out["null"]["coverage_mean"], 355.615)
        self.assertEqual(out["null"]["coverage_min"], 269)
        self.assertEqual(out["null"]["coverage_max"], 433)
        self.assertEqual(out["null"]["target_hit_counts"]["369"], 105)
        self.assertEqual(out["null"]["target_hit_counts"]["432"], 120)
        self.assertEqual(out["null"]["both_hit_count"], 68)

    def test_scope_remains_methodological(self):
        out = run()
        self.assertEqual(out["claim_type"], "STATISTICAL")
        self.assertIn("Synthetic methodology demo", out["scope"])
        self.assertIn("divine intent or absence of divine intent", out["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
