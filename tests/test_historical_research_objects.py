import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HIST = ROOT / "research" / "historical"
PROHIBITED_TOP_LEVEL = {
    "authority_grant",
    "execution_authority",
    "formal_proof",
    "physical_truth",
}


def load_objects():
    return [
        (path, json.loads(path.read_text(encoding="utf-8")))
        for path in sorted(HIST.glob("*.json"))
    ]


def sources_for(obj):
    return obj.get("sources", obj.get("source_claims", []))


def claim_types_for(obj):
    if "claim_types" in obj:
        return set(obj["claim_types"])
    if "claim_type" in obj:
        return {obj["claim_type"]}
    return set()


class TestHistoricalResearchObjects(unittest.TestCase):
    def test_every_historical_object_has_core_boundaries(self):
        objects = load_objects()
        self.assertTrue(objects)
        for path, obj in objects:
            with self.subTest(path=path.name):
                self.assertTrue(obj["object_id"])
                self.assertTrue(obj["standing"])
                self.assertIn("HISTORICAL", claim_types_for(obj))
                self.assertTrue(obj.get("claim") or obj.get("corrected_claim"))
                self.assertTrue(obj["evidence_scope"])
                self.assertTrue(obj["does_not_establish"])
                self.assertFalse(PROHIBITED_TOP_LEVEL & set(obj))

    def test_every_historical_source_is_locator_bound(self):
        for path, obj in load_objects():
            sources = sources_for(obj)
            with self.subTest(path=path.name):
                self.assertTrue(sources)
            for src in sources:
                with self.subTest(path=path.name, source=src.get("source_id")):
                    self.assertTrue(src.get("source_id"))
                    self.assertTrue(src.get("url", "").startswith("https://"))
                    self.assertTrue(src.get("supports"))

    def test_corrected_source_locators(self):
        obj = json.loads((HIST / "metatron_shaddai_314.json").read_text(encoding="utf-8"))
        sources = {s["source_id"]: s for s in obj["source_claims"]}
        self.assertIn("SEFARIA-RASHI-EXODUS-23-21-1", sources)
        self.assertEqual(sources["SEFARIA-SANHEDRIN-38B-19-20"]["url"],
                         "https://www.sefaria.org/Sanhedrin.38b.19-20")
        obj = json.loads((HIST / "overlapping_circles_provenance.json").read_text(encoding="utf-8"))
        jug = next(s for s in obj["sources"] if s["url"].endswith("/250734"))
        self.assertEqual(jug["source_id"], "MET-19.102")

    def test_metatron_candidate_preserves_theological_boundary(self):
        path = HIST / "metatron_shaddai_314.json"
        obj = json.loads(path.read_text(encoding="utf-8"))
        forbidden = {
            "ontological identity between Metatron and God",
            "divine intent inferred from arithmetic alone",
            "a physical mechanism",
        }
        self.assertTrue(forbidden <= set(obj["does_not_establish"]))


if __name__ == "__main__":
    unittest.main()
