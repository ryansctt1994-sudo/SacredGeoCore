import unittest

from research.lab.mythic_compression_demo import run


class TestMythicCompressionDemo(unittest.TestCase):
    def test_seeded_result_is_stable(self):
        out = run()
        self.assertEqual(out["original_active_count"], 32)
        self.assertEqual(out["original_salient_active_count"], 8)
        self.assertEqual(out["trials"], 500)
        self.assertEqual(out["generations"], 30)

        self.assertAlmostEqual(out["neutral"]["jaccard"], 0.23241122380421975)
        self.assertAlmostEqual(out["neutral"]["overall_recall"], 0.2935625)
        self.assertAlmostEqual(out["neutral"]["salient_recall"], 0.301)

        self.assertAlmostEqual(out["salience_selected"]["jaccard"], 0.2753890051770719)
        self.assertAlmostEqual(out["salience_selected"]["overall_recall"], 0.3520625)
        self.assertAlmostEqual(out["salience_selected"]["salient_recall"], 0.69125)

    def test_salience_survives_better_than_total_history(self):
        out = run()
        self.assertGreater(out["salience_selected"]["salient_recall"], 0.65)
        self.assertLess(out["salience_selected"]["jaccard"], 0.30)
        self.assertGreater(out["salient_recall_gain"], 0.35)

    def test_scope_is_not_historical_proof(self):
        out = run()
        self.assertIn("Synthetic communication model only", out["scope"])
        self.assertIn("that myths are historically accurate records", out["does_not_establish"])
        self.assertIn("that motif persistence proves common historical origin", out["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
