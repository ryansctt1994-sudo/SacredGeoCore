"""GEC adversarial statistics: how surprising is a numerical coincidence?

Searching a corpus creates many opportunities for accidental equality.  This
module quantifies them: pair counts, collision counts, seeded null models,
look-elsewhere accounting, and multiple-testing corrections.  All randomness is
drawn from a seeded ``random.Random`` so results are receipt-reproducible.
"""
from __future__ import annotations

import random
from collections import Counter
from fractions import Fraction
from math import comb

from . import hebrew


def value_classes(words, system):
    classes = {}
    for w in words:
        classes.setdefault(hebrew.value(w, system), []).append(w)
    return classes


def collision_pairs(words, system) -> int:
    """Number of unordered word pairs with equal value: sum_v C(n_v, 2)."""
    return sum(comb(len(ws), 2) for ws in value_classes(words, system).values())


def anagram_pairs(words) -> int:
    """Pairs that collide in EVERY additive letter-value system, for free:
    sums are permutation-invariant, so anagrams always match."""
    c = Counter("".join(sorted(hebrew._base(ch) for ch in w)) for w in words)
    return sum(comb(n, 2) for n in c.values())


def null_letter_shuffle(words, system, trials, seed):
    """Null model A: pool every letter of the corpus, shuffle, and re-cut into
    words of the original lengths.  Preserves the length distribution and the
    corpus letter frequencies; destroys lexical structure."""
    rng = random.Random(seed)
    letters = [hebrew._base(ch) for w in words for ch in w]
    lengths = [len(w) for w in words]
    out = []
    for _ in range(trials):
        rng.shuffle(letters)
        fake, i = [], 0
        for L in lengths:
            fake.append("".join(letters[i:i + L]))
            i += L
        out.append(collision_pairs(fake, system))
    return out


def null_value_permutation(words, trials, seed):
    """Null model B: keep the real words, randomly reassign the 22 standard
    values among the 22 letters.  Asks whether the *particular* traditional
    value assignment produces more coincidences than an arbitrary one."""
    rng = random.Random(seed)
    base_words = ["".join(hebrew._base(ch) for ch in w) for w in words]
    vals = [hebrew._STANDARD[ch] for ch in hebrew.LETTERS]
    out = []
    for _ in range(trials):
        rng.shuffle(vals)
        table = dict(zip(hebrew.LETTERS, vals))
        c = Counter(sum(table[ch] for ch in w) for w in base_words)
        out.append(sum(comb(n, 2) for n in c.values()))
    return out


def empirical_p(observed, null, alternative="greater") -> Fraction:
    """Add-one empirical p-value (never exactly zero)."""
    if alternative == "greater":
        k = sum(1 for x in null if x >= observed)
    else:
        k = sum(1 for x in null if x <= observed)
    return Fraction(k + 1, len(null) + 1)


def prob_at_least_one(p_single: Fraction, attempts: int) -> Fraction:
    """Look-elsewhere: P(>= 1 hit) over independent attempts = 1 - (1-p)^k."""
    return 1 - (1 - p_single) ** attempts


def bonferroni(pvals, alpha=Fraction(1, 20)):
    m = len(pvals)
    return [p * m <= alpha for p in pvals]


def benjamini_hochberg(pvals, q=Fraction(1, 20)):
    m = len(pvals)
    order = sorted(range(m), key=lambda i: pvals[i])
    k_max = 0
    for rank, i in enumerate(order, 1):
        if pvals[i] <= Fraction(rank, m) * q:
            k_max = rank
    reject = [False] * m
    for rank, i in enumerate(order, 1):
        if rank <= k_max:
            reject[i] = True
    return reject


def target_hit_rate(words, system, target):
    hits = [w for w in words if hebrew.value(w, system) == target]
    return hits, Fraction(len(hits), len(words))
