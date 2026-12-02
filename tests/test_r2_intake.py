import copy
import json
import tempfile
import unittest
from pathlib import Path

from r2_intake import inspect_packet, load_json, main, MANIFEST
from smc.receipts import sha256


class TestR2Intake(unittest.TestCase):
    def setUp(self):
        self.invariants = {"exact": "1/3", "letter": "א", "count": 3}
        self.manifest = {"receipts": {
            "A": {"invariants_digest": sha256(self.invariants)},
            "B": {"invariants_digest": sha256({"other": True})},
        }}
        self.record = {
            "object_id": "A",
            "reproducer": {
                "name_or_handle": "synthetic-test",
                "implementation_repo": "https://example.org/test",
                "commit": "a" * 40,
                "language": "Python",
                "runtime": "3.11",
                "dependencies": [],
            },
            "invariants": self.invariants,
            "invariants_digest": sha256(self.invariants),
            "self_checks_passed": True,
            "comparison": "AGREE",
        }
        self.packet = {
            "packet_version": "smc-r2-packet/0.1",
            "attestation": {
                "os": "test", "architecture": "test",
                "precomparison_ref": "synthetic fixture",
                "independence_statement": "synthetic fixture, not external evidence",
                "commands": ["test"],
                "ambiguities": [],
            },
            "records": [self.record],
        }

    def inspect(self):
        return inspect_packet(self.packet, self.manifest)

    def test_partial_match_is_not_independence(self):
        report = self.inspect()
        self.assertEqual(report["summary"]["DIGEST_MATCH"], 1)
        self.assertEqual(report["summary"]["MISSING"], 1)
        self.assertFalse(report["all_target_digests_match"])
        self.assertEqual(report["independence"], "NOT VERIFIED")
        self.assertEqual(report["governance"]["promotion"], "HOLD")
        self.assertEqual(report, self.inspect())
        self.assertEqual(report["report_digest"],
                         sha256({k: v for k, v in report.items() if k != "report_digest"}))

    def test_complete_match_still_cannot_promote(self):
        second = copy.deepcopy(self.record)
        second.update(object_id="B", invariants={"other": True},
                      invariants_digest=sha256({"other": True}))
        self.packet["records"].append(second)
        report = self.inspect()
        self.assertTrue(report["all_target_digests_match"])
        self.assertEqual(report["R2"], "NOT ESTABLISHED BY THIS REPORT")
        self.assertEqual(report["governance"]["authority"], "O0")

    def test_forged_digest_is_invalid(self):
        self.record["invariants"] = {"exact": "2/3"}
        self.assertEqual(self.inspect()["summary"]["INVALID"], 1)

    def test_genuine_mismatch_is_preserved(self):
        self.record["invariants"] = {"exact": "2/3"}
        self.record["invariants_digest"] = sha256(self.record["invariants"])
        row = self.inspect()["objects"][0]
        self.assertEqual(row["status"], "DIGEST_MISMATCH")
        self.assertFalse(row["comparison_consistent"])
        self.record["comparison"] = "DISAGREE"
        self.assertTrue(self.inspect()["objects"][0]["comparison_consistent"])

    def test_false_self_check_and_nonboolean(self):
        self.record["self_checks_passed"] = False
        self.assertEqual(self.inspect()["summary"]["SELF_CHECK_FAILED"], 1)
        self.record["self_checks_passed"] = "true"
        self.assertEqual(self.inspect()["summary"]["INVALID"], 1)

    def test_duplicate_and_unknown_ids_rejected(self):
        self.packet["records"].append(copy.deepcopy(self.record))
        with self.assertRaisesRegex(ValueError, "duplicate object_id"):
            self.inspect()
        self.packet["records"][1]["object_id"] = "UNKNOWN"
        with self.assertRaisesRegex(ValueError, "unknown object_id"):
            self.inspect()

    def test_incomplete_metadata_rejected(self):
        del self.record["reproducer"]["commit"]
        self.assertEqual(self.inspect()["summary"]["INVALID"], 1)
        del self.packet["attestation"]["independence_statement"]
        with self.assertRaisesRegex(ValueError, "independence_statement"):
            self.inspect()

    def test_inconsistent_comparison_rejected(self):
        self.record["comparison"] = "DISAGREE"
        self.assertEqual(self.inspect()["summary"]["INVALID"], 1)

    def test_programmatic_intake_rejects_type_coercion(self):
        from fractions import Fraction
        for value in (Fraction(1, 2), (1, 2), 0.5, {1: "not a JSON key"}):
            with self.subTest(value=value):
                self.record["invariants"] = {"exact": value}
                with self.assertRaisesRegex(ValueError, "JSON"):
                    self.inspect()

    def test_legacy_digest_is_not_a_typed_semantic_commitment(self):
        from fractions import Fraction
        self.assertEqual(sha256(Fraction(1, 2)), sha256("1/2"))
        # Wire text can match a legacy receipt, but is not a typed proof.
        self.record["invariants"] = {"exact": "1/2"}
        self.record["invariants_digest"] = sha256(self.record["invariants"])
        self.manifest["receipts"]["A"]["invariants_digest"] = self.record["invariants_digest"]
        self.assertEqual(self.inspect()["independence"], "NOT VERIFIED")

    def test_strict_json_parser(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "packet.json"
            for raw in ('{"x": 1, "x": 2}', '{"x": 1.0}', '{"x": NaN}', '{"x": Infinity}'):
                with self.subTest(raw=raw):
                    path.write_text(raw, encoding="utf-8")
                    with self.assertRaises(ValueError):
                        load_json(path)

    def test_repository_target_with_synthetic_record(self):
        manifest = load_json(MANIFEST)
        oid = "SGC.VESICA"
        receipt = load_json(MANIFEST.parent / (oid + ".json"))
        self.record.update(object_id=oid, invariants=receipt["invariants"],
                           invariants_digest=receipt["invariants_digest"])
        report = inspect_packet(self.packet, manifest)
        self.assertEqual(report["summary"]["DIGEST_MATCH"], 1)
        self.assertEqual(report["summary"]["MISSING"], len(manifest["receipts"]) - 1)
        # This fixture deliberately copies a receipt. Matching it is not R2.
        self.assertEqual(report["independence"], "NOT VERIFIED")

    def test_cli_exit_codes(self):
        from contextlib import redirect_stdout, redirect_stderr
        from io import StringIO

        manifest = load_json(MANIFEST)
        oid = "SGC.VESICA"
        receipt = load_json(MANIFEST.parent / (oid + ".json"))
        self.record.update(object_id=oid, invariants=receipt["invariants"],
                           invariants_digest=receipt["invariants_digest"])
        with tempfile.TemporaryDirectory() as tmp, redirect_stderr(StringIO()):
            path = Path(tmp) / "packet.json"
            path.write_text(json.dumps(self.packet), encoding="utf-8")
            with redirect_stdout(StringIO()) as out:
                self.assertEqual(main([str(path)]), 0)
            self.assertEqual(json.loads(out.getvalue())["manifest_digest"], sha256(manifest))
            self.record["self_checks_passed"] = False
            path.write_text(json.dumps(self.packet), encoding="utf-8")
            with redirect_stdout(StringIO()):
                self.assertEqual(main([str(path)]), 1)
            path.write_text("not JSON", encoding="utf-8")
            self.assertEqual(main([str(path)]), 2)


if __name__ == "__main__":
    unittest.main()
