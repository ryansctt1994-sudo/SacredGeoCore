"""GEC - Hebrew normalization and explicitly named gematria systems.

There is no single operation called "gematria".  Every value is computed under a
named system  G_m(w) = sum_i v_m(l_i), and the system id travels with the value.
"""
from __future__ import annotations

import unicodedata

NORMALIZATION_PROFILE = "HEB-NFKD-CONSONANTAL/1"

# The 22 letters in alphabetical order, and the five final forms.
LETTERS = "אבגדהוזחטיכלמנסעפצקרשת"
FINALS = {"ך": "כ", "ם": "מ", "ן": "נ", "ף": "פ", "ץ": "צ"}
HEBREW_LETTERS = set(LETTERS) | set(FINALS)

_STANDARD = dict(zip(LETTERS, [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400]))
_GADOL_FINALS = {"ך": 500, "ם": 600, "ן": 700, "ף": 800, "ץ": 900}


def normalize(text: str) -> dict:
    """Consonantal normalization.

    NFKD decomposes presentation forms (e.g. U+FB2A shin-with-dot, U+FB4F the
    alef-lamed ligature) and separates points; then niqqud, cantillation and
    all non-letters are removed.  Final forms are *kept* (some systems need
    them).  Whitespace / maqaf separate words.  Removed characters are reported.
    """
    decomposed = unicodedata.normalize("NFKD", text)
    words, cur, removed = [], [], {}
    for ch in decomposed:
        if ch in HEBREW_LETTERS:
            cur.append(ch)
        elif ch.isspace() or ch == "־":  # maqaf
            if cur:
                words.append("".join(cur))
                cur = []
        else:
            removed[f"U+{ord(ch):04X}"] = removed.get(f"U+{ord(ch):04X}", 0) + 1
    if cur:
        words.append("".join(cur))
    return {"profile": NORMALIZATION_PROFILE, "words": words, "removed": dict(sorted(removed.items()))}


def _base(ch: str) -> str:
    return FINALS.get(ch, ch)


def _katan(v: int) -> int:
    while v % 10 == 0:
        v //= 10
    return v


def _atbash(ch: str) -> str:
    i = LETTERS.index(_base(ch))
    return LETTERS[21 - i]


def _albam(ch: str) -> str:
    i = LETTERS.index(_base(ch))
    return LETTERS[(i + 11) % 22]


SYSTEMS = {
    "HECHRACHI": {"description": "standard (absolute) value; finals take the value of the base letter",
                  "value": lambda ch: _STANDARD[_base(ch)]},
    "GADOL": {"description": "standard value, except finals = 500..900 (ך ם ן ף ץ)",
              "value": lambda ch: _GADOL_FINALS.get(ch, _STANDARD[_base(ch)])},
    "KATAN": {"description": "reduced value: standard value with trailing zeros removed (1..9)",
              "value": lambda ch: _katan(_STANDARD[_base(ch)])},
    "SIDURI": {"description": "ordinal position 1..22; finals take the base letter's position",
               "value": lambda ch: LETTERS.index(_base(ch)) + 1},
    "ATBASH>HECHRACHI": {"description": "atbash substitution (א<->ת, ב<->ש, ...) then HECHRACHI",
                         "value": lambda ch: _STANDARD[_atbash(ch)]},
    "ALBAM>HECHRACHI": {"description": "albam substitution (shift by 11) then HECHRACHI",
                        "value": lambda ch: _STANDARD[_albam(ch)]},
}


def value(word: str, system: str = "HECHRACHI") -> int:
    v = SYSTEMS[system]["value"]
    for ch in word:
        if ch not in HEBREW_LETTERS:
            raise ValueError(f"unnormalized character {ch!r} (U+{ord(ch):04X}); call normalize() first")
    return sum(v(ch) for ch in word)


def letter_table(system: str) -> dict:
    v = SYSTEMS[system]["value"]
    return {ch: v(ch) for ch in LETTERS + "".join(FINALS)}


# Canonical test vectors (arithmetic only; meaning is out of scope): data/gematria_test_vectors.json
from ..data import gematria_vectors

TEST_VECTORS = gematria_vectors()
