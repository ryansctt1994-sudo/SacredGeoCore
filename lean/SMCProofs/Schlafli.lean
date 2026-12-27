/-!
# Exactly five Schläfli symbols

A regular polyhedron `{p, q}` (p-gon faces, q of them at each vertex) needs
`p, q ≥ 3`, and its face angles at a vertex must sum to less than 2π. That
condition is equivalent to `(p − 2)(q − 2) < 4`. We prove that exactly five
pairs satisfy it.

Scope: this is the arithmetic heart of the classification. The geometric
equivalence of the angle condition with this inequality, and the existence of
each solid, are cited (Euclid XIII.18 and its following remark). The existence of
each solid is also checked exactly by the Python kernel (receipt `SGC.PLATONIC`).
-/

namespace SMC

abbrev Admissible (p q : Nat) : Prop := 3 ≤ p ∧ 3 ≤ q ∧ (p - 2) * (q - 2) < 4

theorem p_le_five {p q : Nat} (h : Admissible p q) : p ≤ 5 := by
  obtain ⟨_, hq, hlt⟩ := h
  apply Classical.byContradiction
  intro hc
  have h1 : 4 ≤ p - 2 := by omega
  have h2 : 1 ≤ q - 2 := by omega
  exact absurd (Nat.lt_of_le_of_lt (Nat.mul_le_mul h1 h2) hlt) (by decide)

theorem q_le_five {p q : Nat} (h : Admissible p q) : q ≤ 5 := by
  obtain ⟨hp, _, hlt⟩ := h
  apply Classical.byContradiction
  intro hc
  have h1 : 1 ≤ p - 2 := by omega
  have h2 : 4 ≤ q - 2 := by omega
  exact absurd (Nat.lt_of_le_of_lt (Nat.mul_le_mul h1 h2) hlt) (by decide)

/-- The five Schläfli symbols: tetrahedron, octahedron, cube, icosahedron, dodecahedron. -/
def platonic : List (Nat × Nat) := [(3, 3), (3, 4), (4, 3), (3, 5), (5, 3)]

/-- Classification: `{p, q}` is admissible iff it is one of the five. -/
theorem classification (p q : Nat) : Admissible p q ↔ (p, q) ∈ platonic := by
  constructor
  · intro h
    have hp5 := p_le_five h
    have hq5 := q_le_five h
    obtain ⟨hp3, hq3, hlt⟩ := h
    have hp : p = 3 ∨ p = 4 ∨ p = 5 := by omega
    have hq : q = 3 ∨ q = 4 ∨ q = 5 := by omega
    rcases hp with rfl | rfl | rfl <;> rcases hq with rfl | rfl | rfl <;>
      first | decide | exact absurd hlt (by decide)
  · intro h
    simp [platonic] at h
    rcases h with ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ | ⟨rfl, rfl⟩ <;> decide

theorem exactly_five : platonic.length = 5 ∧ platonic.Nodup := by decide

end SMC
