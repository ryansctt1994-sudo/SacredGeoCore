import copy
import unittest
from fractions import Fraction

from candidate_evidence.typed_evidence import (DOMAIN, ENCODING, canonical_typed_bytes,
                                envelope, parse_json, typed_digest)


class TestTypedEvidence(unittest.TestCase):
    def test_fraction_text_and_integer_are_distinct(self):
        a = envelope("TEST.OBJECT", "schema/demo/1", Fraction(1, 2))
        b = envelope("TEST.OBJECT", "schema/demo/1", "1/2")
        c = envelope("TEST.OBJECT", "schema/demo/1", 1)
        self.assertEqual(a["value"], {"t": "rat", "n": "1", "d": "2"})
        self.assertNotEqual(typed_digest(a), typed_digest(b))
        self.assertNotEqual(typed_digest(a), typed_digest(c))
        self.assertTrue(canonical_typed_bytes(a).startswith(DOMAIN))

    def test_domain_and_identity_bindings(self):
        a = envelope("TEST.A", "schema/demo/1", {"x": 1})
        self.assertNotEqual(typed_digest(a), typed_digest(envelope("TEST.B", "schema/demo/1", {"x": 1})))
        self.assertNotEqual(typed_digest(a), typed_digest(envelope("TEST.A", "schema/demo/2", {"x": 1})))

    def test_map_order_does_not_affect_digest(self):
        self.assertEqual(typed_digest(envelope("A", "schema/1", {"b": 2, "a": Fraction(2, 4)})),
                         typed_digest(envelope("A", "schema/1", {"a": Fraction(1, 2), "b": 2})))

    def test_reject_ambiguous_noncanonical_nodes(self):
        base = envelope("A", "schema/1", Fraction(1, 2))
        for node in ({"t": "rat", "n": "2", "d": "4"},
                     {"t": "rat", "n": "1", "d": "-2"},
                     {"t": "int", "v": "01"},
                     {"t": "bool", "v": 1},
                     {"t": "str", "v": "a", "extra": 0},
                     {"t": "map", "entries": [["x", {"t": "null"}], ["x", {"t": "null"}]]},
                     {"t": "map", "entries": [["z", {"t": "null"}], ["a", {"t": "null"}]]}):
            with self.subTest(node=node):
                v = copy.deepcopy(base)
                v["value"] = node
                with self.assertRaises(ValueError):
                    typed_digest(v)

    def test_reject_runtime_float_and_unsupported_types(self):
        for value in (0.5, (1, 2), {1: 2}):
            with self.subTest(value=value), self.assertRaises(TypeError):
                envelope("A", "schema/1", value)

    def test_strict_wire_parser(self):
        for wire in ('{"x": 1, "x": 2}', '{"v": 0.5}', '{"v": NaN}'):
            with self.assertRaises(ValueError):
                parse_json(wire)

    def test_fixed_migration_vectors_synthetic_not_receipts(self):
        # These vectors document a NEW encoding. They are not v0.1 digests.
        self.assertEqual(ENCODING, "smc-typed-invariants/1")
        self.assertEqual(typed_digest(envelope("SYNTHETIC.ONE", "schema/synthetic/1", Fraction(1, 2))),
                         "3f53c6731b12433f57d5bf6f60959910b9726c04fbd39f5c6eb48f08a10125e3")
        self.assertEqual(typed_digest(envelope("SYNTHETIC.ONE", "schema/synthetic/1", "1/2")),
                         "6f2a6e87e9d5d2a807a7901deea2753314f715205803b03e033212466589ff2f")


if __name__ == "__main__":
    unittest.main()
