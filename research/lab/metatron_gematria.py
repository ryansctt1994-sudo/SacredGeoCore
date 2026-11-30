"""Metatron / Shaddai gematria sensitivity experiment.

This is a LAB object, not a v0.1 FORGE receipt.  It uses the already-defined
GEC.HEBREW.SYSTEMS engine to ask a narrow question:

    How stable is the famous מטטרון = שדי equality across named systems
    and across a documented spelling variant?

The experiment measures arithmetic sensitivity only.  Historical and theological
interpretation lives outside this module.
"""
from __future__ import annotations

import json

from smc.gematria import hebrew

WORDS = {
    "metatron": "מטטרון",
    "metatron_variant": "מיטטרון",
    "shaddai": "שדי",
    "mashiach": "משיח",
}


def value_matrix() -> dict:
    return {
        label: {system: hebrew.value(word, system) for system in hebrew.SYSTEMS}
        for label, word in WORDS.items()
    }


def equality_profile() -> dict:
    matrix = value_matrix()
    systems = list(hebrew.SYSTEMS)
    metatron_shaddai = [
        system
        for system in systems
        if matrix["metatron"][system] == matrix["shaddai"][system]
    ]
    variant_shaddai = [
        system
        for system in systems
        if matrix["metatron_variant"][system] == matrix["shaddai"][system]
    ]
    return {
        "experiment_id": "LAB.GEC.METATRON.SHADDAI.SENSITIVITY.001",
        "claim_type": "COMPUTATIONAL",
        "evidentiary_scope": "arithmetic sensitivity under six named systems and fixed spellings",
        "normalization_profile": hebrew.NORMALIZATION_PROFILE,
        "words": WORDS,
        "values": matrix,
        "metatron_equals_shaddai_systems": metatron_shaddai,
        "variant_equals_shaddai_systems": variant_shaddai,
        "systems_tested": systems,
        "does_not_establish": [
            "divine intent",
            "ontological identity",
            "historical priority",
            "physical causation",
        ],
    }


if __name__ == "__main__":
    print(json.dumps(equality_profile(), ensure_ascii=False, sort_keys=True, indent=2))
