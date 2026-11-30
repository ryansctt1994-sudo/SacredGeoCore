# Maths of God — exceptional mathematics research program

**Status:** research proposal and experimental implementation. "Maths of God" is an
interdisciplinary working title, not an accepted mathematical category or evidence
of divinity. This is a scoped synthesis of the supplied research report, whose
final section was incomplete. It is not a verbatim archive or full citation audit.

## Executive direction

SacredGeoCore investigates rigid algebraic and geometric structures by exact
computation, formal proof and reproducibility. Mathematics, theoretical physics,
empirical physics and metaphysics remain separate claim domains.

The four real unital normed division algebras have dimensions 1, 2, 4, 8.
Octonions are alternative rather than associative; their automorphism group is
compact G2. Spin(8) triality permutes its vector and two chiral spinor representations.
The Albert algebra H3(O) connects octonions to the Cayley plane and compact F4;
the Freudenthal–Tits magic square connects division algebras to F4, E6, E7, E8.
These are literature-backed mathematical relationships, not claims that this
repository has independently proved all of them.

## Phase 1: EXM.ALBERT (experimental)

Run from the repository root:

    python -m research.albert
    python -m unittest tests.test_albert -v

The coordinates are rational: three real diagonal coordinates and three
octonionic upper entries, with conjugate lower entries. This gives dimension 27.
The product is (XY + YX)/2, with ordinary two-factor octonionic matrix products.
No associativity of three-factor octonionic matrix products is assumed.

The sparse structure constants for B = 2 times the Jordan product are integral.
Closure is checked by reconstructing each basis product as a Hermitian matrix.
Unit and commutativity are checked on bases. The Jordan identity is cubic in x
and linear in y: B(B(x,x),B(x,y)) = B(x,B(B(x,x),y)).
Its symmetric polarization has three cyclic summands. Checking all 3,654
unordered basis triples and 27 basis y vectors (98,658 cases) exhausts its
coefficients over Q, and therefore over R by scalar extension.
The common scaling factor of 8 cancels.

The derivation equations are linear in 729 unknowns. Exact sparse elimination
computes nullity, expected 52. This is not an identification of Lie brackets,
a root system or a proof of group isomorphism with F4.

For upper entries u=X01, v=X02, w=X12 the cubic norm is
abc - a*N(w) - b*N(v) - c*N(u) + 2*Re((u*w)*conj(v)),
where N is the squared octonionic norm. Tests compare this with the trace
formula for selected rational inputs and check the adjoint identity. These
examples are not exhaustive proofs. A trace-one idempotent constructed from
(1,u,0) gives a restricted family of rational Cayley-plane points, not a full
parameterization.

The test suite includes a dense matrix reference using recursive Cayley–Dickson
multiplication, compared on every unordered basis pair. This shares the
underlying octonion convention and is not an external reproducer.

The experimental receipt is emitted to stdout, uses the existing canonical
receipt helpers, hashes its source dependencies, and does not enter the
committed v0.1 manifest. No new R1/R2 status is asserted. O0 / HOLD /
UNESTABLISHED remain unchanged. Review and CI are required before adoption.

## Research backlog and gates

| Object (proposed) | Deliverable | Gate |
|---|---|---|
| EXM.G2.STRUCTURE | Octonion derivation basis, brackets, root data | Exact closure and identification proof |
| EXM.TRIALITY | Vector/spinor trilinear invariant | Explicit representations and identity checks |
| EXM.ALBERT | Jordan algebra, cubic norm, derivations | Review, CI, formal proof and independent witness |
| EXM.CAYLEY_PLANE | Trace-one projections, incidence and charts | Exact incidence checks and geometric proofs |
| EXM.F4.STRUCTURE | Derivation brackets and root structure | Identify real form; dimension alone insufficient |
| EXM.MAGIC_SQUARE | Division-algebra constructions and brackets | Jacobi identity and Lie-type identification |
| EXM.E8.ROOTS | 240 exact roots, reflections and Cartan data | Root-system verification |
| PHY.SUSY.DIMENSIONS | Division-algebra spinors and SUSY identities | Theory-scoped derivation, no empirical inference |
| PHY.G2.HOLONOMY | Positive 3-forms, metric and torsion | Distinguish pointwise G2 from torsion-free holonomy |
| LOOM.MATHEMATICAL_ONTOLOGY | Platonism, structuralism, theology | Source-audited interpretation only |

## Physics and metaphysics boundaries

The 3,4,6,10 supersymmetric Yang–Mills dimension pattern is a result within
specific theoretical constructions, not proof of extra physical dimensions.
G2-holonomy compactification and E8×E8 heterotic models are theoretical
frameworks, not experimental confirmation of octonionic unification.
Division-algebra particle models require full dynamics, observed parameters
and independently testable predictions. Neither mathematical elegance nor
theoretical compatibility establishes divine agency, intent or existence.
Interpretive research belongs in LOOM and cannot serve as FORGE evidence.

## Starting bibliography

- John C. Baez, *The Octonions*, Bull. AMS 39 (2002), 145–205.
  https://math.ucr.edu/home/baez/octonions/
- C. H. Barton and A. Sudbery, *Magic squares and matrix models of Lie algebras*,
  Advances in Mathematics 180 (2003), 596–647. https://arxiv.org/abs/math/0203010
- J. C. Baez and J. Huerta, *Division Algebras and Supersymmetry I*.
  https://math.ucr.edu/home/baez/sym.pdf

The bibliography is an initial set of checked reference leads, not a complete
audit of the supplied report's historical, physical or philosophical citations.
