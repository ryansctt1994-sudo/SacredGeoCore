"""SMC Reference Kernel v0.1 - builds every receipt.

Each object: specification -> exact construction -> deterministic checks ->
canonical receipt.  Interpretation (LOOM) is attached separately, flagged
non-evidentiary, and never enters ``checks`` or ``invariants``.
"""
from __future__ import annotations

import hashlib
from fractions import Fraction
from itertools import combinations
from math import comb
from pathlib import Path

from . import STATUS, __version__, data
from .firewall import Claim, ClaimType, Evidence, EvidenceKind as EK, FORBIDDEN_PROMOTIONS, audit, claim_record
from .receipts import check, make_receipt, sha256

ROOT = Path(__file__).resolve().parent


def source_digest() -> str:
    h = hashlib.sha256()
    for p in sorted(ROOT.rglob("*.py")):
        h.update(p.relative_to(ROOT).as_posix().encode() + b"\0" + p.read_bytes() + b"\0")
    return h.hexdigest()


def implementation() -> dict:
    return {"name": "smc-primary", "version": __version__,
            # the supported runtime, not the running interpreter: results must not
            # depend on the CPython version, and `smc verify` enforces that
            "runtime": "CPython>=3.11, stdlib only",
            "source_digest": source_digest()}


def loom(kind: ClaimType, text: str, provenance: str) -> dict:
    return {"type": kind.value, "text": text, "provenance": provenance, "evidentiary": False}


def _exhaustive(ref):
    return Evidence(EK.EXHAUSTIVE_COMPUTATION, ref)


# ---------------------------------------------------------------- geometry
def r_pentagram():
    from .geometry import pentagram
    checks, inv, _ = pentagram.verify()
    c = Claim("SGC.PENTAGRAM.PHI", ClaimType.MATH,
              "In a regular pentagon, diagonal/side = phi; intersecting diagonals cut each other in "
              "extreme and mean ratio and the greater segment equals the side.",
              (_exhaustive("exact construction in Q(sqrt5)(sqrt(10+2sqrt5))"),
               Evidence(EK.PROOF, "Euclid, Elements XIII.8")))
    return make_receipt(object_id="SGC.PENTAGRAM.PHI", domain="geometry", claim=claim_record(c),
                        implementation=implementation(),
                        spec={"field": pentagram.K.name, "circumradius": 1,
                              "vertices": "P_k = (cos 72k deg, sin 72k deg), k=0..4",
                              "diagonal_under_test": "P0P2 crossed by P1P4 at X and P1P3 at Y"},
                        checks=checks, invariants=inv,
                        loom=[loom(ClaimType.HISTORICAL,
                                   "The pentagram was used as an emblem by the Pythagorean school.",
                                   "commonly reported in secondary literature; citation not verified in-kernel")])


def r_vesica():
    from .geometry import vesica
    checks, inv, g = vesica.verify()
    c = Claim("SGC.VESICA", ClaimType.MATH,
              "Two unit circles through each other's centres meet in exactly two points forming two "
              "equilateral triangles with the centres; lens height/width = sqrt3.",
              (_exhaustive("exact construction in Q(sqrt3)"), Evidence(EK.PROOF, "Euclid, Elements I.1")))
    return make_receipt(object_id="SGC.VESICA", domain="geometry", claim=claim_record(c),
                        implementation=implementation(),
                        spec={"field": "Q(sqrt3)", "C1": [0, 0], "C2": [1, 0], "radius": 1},
                        checks=checks, invariants=inv, notes=g["notes"])


def r_platonic():
    from .geometry import polyhedra
    checks, inv, _ = polyhedra.verify()
    c = Claim("SGC.PLATONIC", ClaimType.MATH,
              "The five given vertex sets are convex regular polyhedra satisfying V-E+F=2, dual in pairs "
              "(tetra self-dual, cube-octa, dodeca-icosa); exactly five Schlafli symbols satisfy the vertex "
              "angle-defect condition.",
              (_exhaustive("exact hull enumeration over Q(sqrt5)"),
               Evidence(EK.PROOF, "Euclid, Elements XIII.18 and following remark")))
    return make_receipt(object_id="SGC.PLATONIC", domain="geometry", claim=claim_record(c),
                        implementation=implementation(),
                        spec={"field": "Q(sqrt5)", "solids": polyhedra.SOLIDS,
                              "face_method": "supporting planes through vertex triples",
                              "edge_method": "vertex pairs shared by exactly two faces",
                              "dual_method": "face centroids"},
                        checks=checks, invariants=inv,
                        loom=[loom(ClaimType.HISTORICAL,
                                   "Plato's Timaeus associates four of the solids with the classical elements "
                                   "and the fifth with the cosmos as a whole.",
                                   "Plato, Timaeus 53c-56c (citation not verified in-kernel)"),
                              loom(ClaimType.SYMBOLIC,
                                   "Element associations are intellectual history; the kernel certifies only the geometry.",
                                   "firewall note")])


# ---------------------------------------------------------------- gematria
def r_gematria():
    from .gematria import hebrew
    checks = []
    for w, s, v in hebrew.TEST_VECTORS:
        got = hebrew.value(w, s)
        checks.append(check(f"vector.{s}.{w}", got == v, {"expected": v, "computed": got}))
    pointed = "בְּרֵאשִׁ֖ית בָּרָ֣א אֱלֹהִ֑ים"
    n = hebrew.normalize(pointed)
    checks.append(check("normalize.strips_points_and_cantillation", n["words"] == ["בראשית", "ברא", "אלהים"]))
    n2 = hebrew.normalize("שׁﭏ")  # shin-with-shin-dot, alef-lamed ligature
    checks.append(check("normalize.presentation_forms", n2["words"] == ["שאל"]))
    checks.append(check("normalize.keeps_finals", hebrew.normalize("שָׁלוֹם")["words"] == ["שלום"]))
    tables = {s: hebrew.letter_table(s) for s in hebrew.SYSTEMS}
    checks.append(check("system.atbash_involution",
                        all(hebrew._atbash(hebrew._atbash(c)) == c for c in hebrew.LETTERS)))
    checks.append(check("system.albam_involution",
                        all(hebrew._albam(hebrew._albam(c)) == c for c in hebrew.LETTERS)))
    checks.append(check("system.standard_total", sum(tables["HECHRACHI"][c] for c in hebrew.LETTERS) == 1495))
    inv = {
        "normalization_profile": hebrew.NORMALIZATION_PROFILE,
        "normalized_sample": n["words"],
        "test_vectors": [[w, s, hebrew.value(w, s)] for w, s, _ in hebrew.TEST_VECTORS],
        "letter_tables": tables,
    }
    c = Claim("GEC.HEBREW.SYSTEMS", ClaimType.COMPUTATIONAL,
              "Under the named systems and normalization profile, the listed words have the listed values; "
              "in particular G_HECHRACHI(אחד) = G_HECHRACHI(אהבה) = 13 and G_HECHRACHI(יהוה) = 26.",
              (Evidence(EK.RECEIPT, "this receipt"),))
    return make_receipt(object_id="GEC.HEBREW.SYSTEMS", domain="gematria", claim=claim_record(c),
                        implementation=implementation(),
                        spec={"systems": {k: v["description"] for k, v in hebrew.SYSTEMS.items()},
                              "normalization": hebrew.NORMALIZATION_PROFILE},
                        checks=checks, invariants=inv,
                        loom=[loom(ClaimType.SYMBOLIC,
                                   "אחד ('one') = אהבה ('love') = 13 is a frequently cited homiletic pairing.",
                                   "tradition; citation not verified in-kernel"),
                              loom(ClaimType.SYMBOLIC,
                                   "נכנס יין יצא סוד ('wine enters, secret [sod] exits'; both = 70).",
                                   "rabbinic dictum, attributed to bEruvin 65a; citation not verified in-kernel"),
                              loom(ClaimType.SYMBOLIC,
                                   "Firewall: an arithmetic equality establishes neither a semantic relation "
                                   "nor intent; that requires an independent interpretive basis.",
                                   "SMC doctrine")])


PREREG = data.prereg()


def r_stats():
    from .gematria import corpus, hebrew, stats
    W = corpus.WORDS
    systems = list(hebrew.SYSTEMS)
    alpha = Fraction(PREREG["alpha"])
    T, seed = PREREG["trials"], PREREG["seed"]
    observed, nulls, pvals = {}, {}, []
    for i, s in enumerate(systems):
        obs = stats.collision_pairs(W, s)
        null = stats.null_letter_shuffle(W, s, T, seed + i)
        observed[s] = obs
        nulls[f"A[{s}]"] = null
        pvals.append(stats.empirical_p(obs, null))
    nullB = stats.null_value_permutation(W, T, seed + 100)
    nulls["B[HECHRACHI]"] = nullB
    pvals.append(stats.empirical_p(observed["HECHRACHI"], nullB))
    bh = stats.benjamini_hochberg(pvals, alpha)
    bonf = stats.bonferroni(pvals, alpha)
    tests = []
    for name, p, r1, r2 in zip(PREREG["tests"], pvals, bh, bonf):
        key = name.replace("null_A_letter_shuffle", "A").replace("null_B_value_permutation", "B")
        null = nulls[key]
        tests.append({"test": name, "p_empirical": p, "reject_BH": r1, "reject_bonferroni": r2,
                      "null_mean": Fraction(sum(null), len(null)), "null_max": max(null)})

    # Look-elsewhere: how many "discoveries" of a chosen number does the search space offer?
    look = {}
    for target in (13, 26, 70):
        single = sum(1 for s in systems for w in W if hebrew.value(w, s) == target)
        phrases = sum(1 for s in systems for a, b in combinations(W, 2)
                      if hebrew.value(a, s) + hebrew.value(b, s) == target)
        look[str(target)] = {"single_word_hits_over_all_systems": single,
                             "two_word_phrase_hits_over_all_systems": phrases}
    search_space = {"words": len(W), "systems": len(systems),
                    "word_pairs": comb(len(W), 2),
                    "two_word_phrases_times_systems": comb(len(W), 2) * len(systems),
                    "pairs_at_N_10000": comb(10000, 2)}
    any_rejected = any(bh)
    checks = [
        check("prereg.digest_bound", True, sha256(PREREG)),
        check("corpus.no_duplicates", len(set(W)) == len(W)),
        check("search_space.pairs_at_10000", comb(10000, 2) == 49995000),
        check("structure.anagram_invariance",
              all(hebrew.value(w, s) == hebrew.value(w[::-1], s) for w in W for s in systems),
              "every additive system is permutation-invariant: anagrams always collide"),
        check("analysis.completed_as_preregistered", len(tests) == len(PREREG["tests"])),
    ]
    inv = {"observed_collision_pairs": observed, "anagram_pairs": stats.anagram_pairs(W),
           "tests": tests, "look_elsewhere": look, "search_space": search_space,
           "rng_protocol": "random.Random(seed+i).shuffle over pooled base letters (A); "
                           "random.Random(seed+100).shuffle of 22 standard values (B)"}
    verdict = ("At least one test rejects H0 after BH correction" if any_rejected else
               "No test rejects H0 after BH correction: collisions in DEMO-CORPUS/0 are not unusual "
               "relative to either null model")
    c = Claim("GEC.STATS.DEMO", ClaimType.STATISTICAL, verdict + " (scope: this demo corpus only).",
              (Evidence(EK.PREREGISTRATION, PREREG["id"]), Evidence(EK.NULL_MODEL, "A letter-shuffle; B value-permutation"),
               Evidence(EK.MULTIPLE_TESTING_CORRECTION, "Benjamini-Hochberg q=1/20")))
    return make_receipt(object_id="GEC.STATS.DEMO", domain="gematria-statistics", claim=claim_record(c),
                        implementation=implementation(), spec={"preregistration": PREREG,
                                                               "preregistration_digest": sha256(PREREG)},
                        checks=checks, invariants=inv,
                        notes=["DEMO-CORPUS/0 has no textual provenance; no historical or textual claim follows."])


# ---------------------------------------------------------------- exceptional
def r_hurwitz():
    from .exceptional import cayley_dickson as cd
    props, checks = {}, []
    for n in range(5):
        row = {}
        for label, fn in (("commutative", cd.check_commutative), ("associative", cd.check_associative),
                          ("alternative", cd.check_alternative), ("composition", cd.check_composition)):
            ok, cex = fn(n)
            row[label] = ok
            if cex is not None:
                checks.append(check(f"{cd.NAMES[n]}.{label}.counterexample_found", True, cex))
        zd = cd.find_zero_divisor(n) if n >= 1 else None
        row["zero_divisor_of_form_ei+ej_found"] = zd is not None
        if zd:
            x, y = zd
            checks.append(check(f"{cd.NAMES[n]}.zero_divisor", cd.is_zero(cd.mul(x, y)) and cd.norm(x) * cd.norm(y) != 0,
                                {"x": cd.fmt(x), "y": cd.fmt(y), "xy": "0"}))
        props[cd.NAMES[n]] = {"dim": 1 << n, **row}
    expected = {"R": (True, True, True, True), "C": (True, True, True, True), "H": (False, True, True, True),
                "O": (False, False, True, True), "S": (False, False, False, False)}
    for k, (c_, a_, al_, n_) in expected.items():
        p = props[k]
        checks.append(check(f"{k}.profile_matches_theory",
                            (p["commutative"], p["associative"], p["alternative"], p["composition"]) == (c_, a_, al_, n_)))
    normed = [k for k, p in props.items() if p["composition"]]
    checks.append(check("ladder.normed_dimensions_1_2_4_8", [props[k]["dim"] for k in normed] == [1, 2, 4, 8],
                        "within this Cayley-Dickson ladder; Hurwitz's theorem (all normed division algebras) "
                        "is cited, not re-proved"))
    # sample-level sanity for O: inverse and conjugation anti-automorphism on exact rationals
    x = tuple(Fraction(k + 1, k + 2) for k in range(8))
    y = tuple(Fraction((-1) ** k * (2 * k + 1), 3) for k in range(8))
    one = cd.basis(3, 0)
    checks.append(check("O.inverse_sample", cd.mul(x, cd.inverse(x)) == one))
    checks.append(check("O.conjugation_antiautomorphism_sample", cd.conj(cd.mul(x, y)) == cd.mul(cd.conj(y), cd.conj(x))))
    z = tuple(Fraction(k * k - 3, 5) for k in range(8))
    m = cd.mul
    checks.append(check("O.moufang_sample", m(m(z, x), m(y, z)) == m(m(z, m(x, y)), z),
                        "(zx)(yz) = (z(xy))z on exact rational samples (sampled, not exhaustive)"))
    checks.append(check("O.flexible_sample", m(m(x, y), x) == m(x, m(y, x))))
    lines = cd.fano_lines()
    pairs_ok = all(sum(1 for L in lines if a in L and b in L) == 1 for a, b in combinations(range(1, 8), 2))
    checks.append(check("O.fano_plane", len(lines) == 7 and pairs_ok,
                        "imaginary-unit triples form a Steiner triple system S(2,3,7)"))
    inv = {"properties": props, "fano": {"points": 7, "lines": len(lines), "steiner_2_3_7": pairs_ok}}
    c = Claim("EXM.HURWITZ_LADDER", ClaimType.MATH,
              "In the Cayley-Dickson ladder over Q: C commutative/associative; H loses commutativity; O loses "
              "associativity but is alternative and a composition algebra; S is neither and has zero divisors.",
              (_exhaustive("multilinear basis checks, exact rationals"),
               Evidence(EK.PROOF, "Hurwitz 1898; Baez, 'The Octonions', Bull. AMS 39 (2002)")))
    return make_receipt(object_id="EXM.HURWITZ_LADDER", domain="exceptional", claim=claim_record(c),
                        implementation=implementation(),
                        spec={"convention": "(a,b)(c,d) = (ac - d* b, d a + b c*), (a,b)* = (a*, -b)",
                              "scalars": "Q (fractions.Fraction)",
                              "method": "exhaustive multilinear/polarized basis checks"},
                        checks=checks, invariants=inv,
                        loom=[loom(ClaimType.SPECULATIVE,
                                   "Octonions appear in research programmes in particle physics; this kernel makes "
                                   "no PHYSICAL claim.", "firewall note")])


def r_derivations(n_values, object_id, witnessable=True):
    from .exceptional import cayley_dickson as cd, derivations as dv
    dims = {cd.NAMES[n]: dv.derivation_dimension(n) for n in n_values}
    expected = {"R": 0, "C": 0, "H": 3, "O": 14, "S": 14}
    checks = [check(f"Der({k}).dim", v == expected[k], {"computed": v, "literature": expected[k]}) for k, v in dims.items()]
    c = Claim(object_id, ClaimType.MATH,
              "dim_Q Der(A) for the listed Cayley-Dickson algebras: " +
              ", ".join(f"Der({k})={v}" for k, v in dims.items()) +
              ". (dim 14 = dim g2. Identification with g2 and with the group G2 is cited, not verified here.)",
              (_exhaustive("exact rank of the derivation linear system over Q"),
               Evidence(EK.PROOF, "Cartan 1914 (Der O = g2); Schafer 1954 (Der of Cayley-Dickson algebras)")))
    return make_receipt(object_id=object_id, domain="exceptional", claim=claim_record(c),
                        implementation=implementation(),
                        spec={"method": "solve D(e_i e_j) = D(e_i) e_j + e_i D(e_j) for all i,j; nullity of exact system"},
                        checks=checks, invariants={"derivation_dimensions": dims},
                        notes=[] if witnessable else ["no implementation-diverse witness exists for this object yet"])


# ---------------------------------------------------------------- firewall
def r_firewall():
    receipt_ev = (Evidence(EK.RECEIPT, "GEC.HEBREW.SYSTEMS"),)
    gem = Claim("gem", ClaimType.COMPUTATIONAL, "G(אחד)=G(אהבה)=13", receipt_ev)
    pent = Claim("pent", ClaimType.MATH, "pentagram contains phi", (_exhaustive("SGC.PENTAGRAM.PHI"),))
    sym = Claim("sym", ClaimType.SYMBOLIC, "the pentagram is an ancient emblem", (Evidence(EK.TRADITION, "-"),))
    ai = Claim("ai", ClaimType.SPECULATIVE, "a model suggests a new identity", (Evidence(EK.AI_SUGGESTION, "-"),))
    oct_ = Claim("oct", ClaimType.MATH, "O is alternative", (_exhaustive("EXM.HURWITZ_LADDER"),))
    attempts = [
        ("GEMATRIA_MATCH => DIVINE_INTENT",
         Claim("t1", ClaimType.THEOLOGICAL, "the match proves divine intent", (Evidence(EK.ARGUMENT, "-"),), (gem,), True)),
        ("GEOMETRIC_SIMILARITY => CAUSATION",
         Claim("t2", ClaimType.PHYSICAL, "phi in shells is caused by the pentagram", (), (pent,))),
        ("MATHEMATICAL_BEAUTY => PHYSICAL_TRUTH",
         Claim("t3", ClaimType.PHYSICAL, "octonions must describe nature", (), (oct_,))),
        ("ANCIENT_SYMBOL => MODERN_MATHEMATICS",
         Claim("t4", ClaimType.MATH, "the ancients knew octonions", (), (sym,))),
        ("AI_DISCOVERY => PROOF",
         Claim("t5", ClaimType.MATH, "the model's identity is proven", (Evidence(EK.AI_SUGGESTION, "-"),), (ai,))),
        ("MATHEMATICAL_TRUTH => THEOLOGICAL_PROOF",
         Claim("t6", ClaimType.THEOLOGICAL, "phi proves God", (Evidence(EK.ARGUMENT, "-"),), (pent,), True)),
    ]
    allowed = [
        ("interpretation_permitted",
         Claim("ok1", ClaimType.THEOLOGICAL, "one may read אחד/אהבה homiletically", (Evidence(EK.ARGUMENT, "-"),), (gem,))),
        ("speculation_permitted", ai),
        ("math_with_exhaustive_computation", oct_),
    ]
    checks, results = [], []
    for label, cl in attempts:
        v = audit(cl)
        named = any(label in r for r in v.reasons)
        checks.append(check(f"rejects:{label}", (not v.accepted) and named, v.reasons))
        results.append({"case": label, "accepted": v.accepted})
    for label, cl in allowed:
        v = audit(cl)
        checks.append(check(f"accepts:{label}", v.accepted, v.reasons))
        results.append({"case": label, "accepted": v.accepted})
    checks.append(check("all_named_rules_exercised", {l for l, *_ in FORBIDDEN_PROMOTIONS} == {l for l, _ in attempts}))
    c = Claim("FW.SELFTEST", ClaimType.COMPUTATIONAL, "The firewall rejects each named forbidden promotion and "
              "admits interpretation, speculation and warranted mathematics.", (Evidence(EK.RECEIPT, "this receipt"),))
    return make_receipt(object_id="FW.SELFTEST", domain="firewall", claim=claim_record(c),
                        implementation=implementation(), spec={"rules": [l for l, *_ in FORBIDDEN_PROMOTIONS]},
                        checks=checks, invariants={"cases": results})


BUILDERS = [
    r_pentagram, r_vesica, r_platonic, r_gematria, r_stats, r_hurwitz,
    lambda: r_derivations([0, 1, 2, 3], "EXM.DERIVATIONS"),
    lambda: r_derivations([4], "EXM.DERIVATIONS.SEDENION", witnessable=False),
    r_firewall,
]


def build_all() -> list[dict]:
    return [b() for b in BUILDERS]


def manifest(receipts) -> dict:
    return {"kernel": "SMC Reference Kernel", "version": __version__, "status": STATUS,
            "receipts": {r["object_id"]: {"status": r["status"], "claim_type": r["claim"]["type"],
                                          "firewall_accepted": r["claim"]["firewall"]["accepted"],
                                          "receipt_digest": r["receipt_digest"],
                                          "invariants_digest": r["invariants_digest"]} for r in receipts}}
