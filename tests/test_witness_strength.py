"""The witnesses must be able to DISAGREE.  Each test injects a fault the old,
weaker witnesses could not see and requires the comparator to catch it."""
import copy
import unittest

from smc.kernel import r_derivations, r_firewall
from smc.reproduce import compare
from witness import extended


def _verdict(receipt, witness_entry):
    return compare([receipt], {receipt["object_id"]: witness_entry})["objects"][0]["verdict"]


class TestFirewallWitness(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.primary = r_firewall()

    def test_agrees(self):
        self.assertEqual(_verdict(self.primary, extended.witness_firewall()), "AGREE")

    def test_dropping_named_rules_is_detected_although_verdicts_are_unchanged(self):
        saved = extended._NAMED
        try:
            extended._NAMED = []
            w = extended.witness_firewall()
        finally:
            extended._NAMED = saved
        accepted = [c["accepted"] for c in w["invariants"]["cases"]]
        self.assertEqual(accepted, [c["accepted"] for c in self.primary["invariants"]["cases"]],
                         "fault chosen so the boolean outcomes stay identical")
        self.assertFalse(w["self_checks_passed"])
        w["self_checks_passed"] = True  # even a witness that skips its self-check is caught
        self.assertEqual(_verdict(self.primary, w), "DISAGREE")

    def test_dropping_upstream_propagation_is_detected(self):
        graph = copy.deepcopy(extended.json.loads((extended.DATA / "firewall_cases.json").read_text(encoding="utf-8")))
        for n in graph["claims"].values():
            n.pop("derived_from", None)
        v = extended._evaluate(graph["claims"])
        self.assertTrue(v["p1"]["accepted"])  # without the graph, p1 would wrongly pass
        self.assertFalse(extended._evaluate(
            extended.json.loads((extended.DATA / "firewall_cases.json").read_text(encoding="utf-8"))["claims"])["p1"]["accepted"])

    def test_cycles_refused(self):
        with self.assertRaises(ValueError):
            extended._evaluate({"a": {"type": "MATH", "derived_from": ["b"]}, "b": {"type": "MATH", "derived_from": ["a"]}})


class TestBareiss(unittest.TestCase):
    def test_known_ranks(self):
        R = extended._rank_bareiss
        self.assertEqual(R([{0: 1, 1: 2}, {0: 2, 1: 4}, {1: 1}], 2), 2)
        self.assertEqual(R([{0: 2, 1: 4, 2: 6}, {0: 1, 1: 2, 2: 3}], 3), 1)
        self.assertEqual(R([{1: 3}, {2: 5}, {1: 6, 2: 10}], 3), 2)   # skipped leading column
        self.assertEqual(R([{0: 2, 1: 1}, {0: 4, 1: 3}, {0: 6, 1: 5}], 2), 2)

    def test_hilbert_like_integer_matrix_full_rank(self):
        rows = [{j: (i + 1) ** j for j in range(6)} for i in range(6)]   # Vandermonde: full rank
        self.assertEqual(extended._rank_bareiss(rows, 6), 6)

    def test_sedenion_agrees_and_corruption_is_detected(self):
        primary = r_derivations([4], "EXM.DERIVATIONS.SEDENION", witnessable=True)
        self.assertEqual(_verdict(primary, extended.witness_sedenion_derivations()), "AGREE")
        saved = extended._basis_table_sedenions
        try:
            def corrupted():
                T = saved()
                s, k = T[3][5]
                T[3][5] = (-s, k)       # flip a single structure-constant sign
                return T
            extended._basis_table_sedenions = corrupted
            w = extended.witness_sedenion_derivations()
        finally:
            extended._basis_table_sedenions = saved
        self.assertNotEqual(w["invariants"]["derivation_dimensions"]["S"], 14)  # the fault changed the result
        self.assertEqual(_verdict(primary, w), "WITNESS_SELF_CHECK_FAILED")     # caught by its own check...
        w["self_checks_passed"] = True
        self.assertEqual(_verdict(primary, w), "DISAGREE")                      # ...and by the comparator alone


if __name__ == "__main__":
    unittest.main()
