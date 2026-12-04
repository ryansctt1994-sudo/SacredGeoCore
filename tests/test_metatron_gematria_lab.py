import unittest

from research.lab.metatron_gematria import equality_profile, value_matrix


class TestMetatronGematriaSensitivity(unittest.TestCase):
    def test_standard_values(self):
        m = value_matrix()
        self.assertEqual(m["metatron"]["HECHRACHI"], 314)
        self.assertEqual(m["shaddai"]["HECHRACHI"], 314)
        self.assertEqual(m["metatron_variant"]["HECHRACHI"], 324)
        self.assertEqual(m["mashiach"]["HECHRACHI"], 358)

    def test_314_equality_is_system_specific(self):
        p = equality_profile()
        self.assertEqual(p["metatron_equals_shaddai_systems"], ["HECHRACHI"])
        self.assertEqual(p["variant_equals_shaddai_systems"], [])

    def test_expected_sensitivity_matrix(self):
        m = value_matrix()
        self.assertEqual(
            m["metatron"],
            {
                "HECHRACHI": 314,
                "GADOL": 964,
                "KATAN": 35,
                "SIDURI": 71,
                "ATBASH>HECHRACHI": 202,
                "ALBAM>HECHRACHI": 494,
            },
        )
        self.assertEqual(
            m["shaddai"],
            {
                "HECHRACHI": 314,
                "GADOL": 314,
                "KATAN": 8,
                "SIDURI": 35,
                "ATBASH>HECHRACHI": 142,
                "ALBAM>HECHRACHI": 370,
            },
        )

    def test_lab_result_keeps_claim_boundary(self):
        p = equality_profile()
        self.assertEqual(p["claim_type"], "COMPUTATIONAL")
        self.assertIn("divine intent", p["does_not_establish"])
        self.assertIn("ontological identity", p["does_not_establish"])


if __name__ == "__main__":
    unittest.main()
