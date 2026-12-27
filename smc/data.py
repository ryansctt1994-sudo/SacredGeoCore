"""Shared specification inputs (data, not code) - read by the kernel and by witnesses."""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"


def demo_corpus() -> list[str]:
    lines = (DATA / "demo_corpus_0.txt").read_text(encoding="utf-8").splitlines()
    return [l.strip() for l in lines if l.strip() and not l.startswith("#")]


def prereg() -> dict:
    return json.loads((DATA / "prereg_gec_stats_demo.json").read_text(encoding="utf-8"))


def gematria_vectors() -> list:
    return [tuple(v) for v in json.loads((DATA / "gematria_test_vectors.json").read_text(encoding="utf-8"))]


def firewall_cases() -> dict:
    return json.loads((DATA / "firewall_cases.json").read_text(encoding="utf-8"))
