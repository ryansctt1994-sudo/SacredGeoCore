import SMCProofs.Phi

/-!
# The regular pentagon: diagonal² = φ² · side²

By the chord law on the unit circle, a chord subtending angle θ has squared length
`2 − 2cos θ`. The kernel's specification uses `2cos 72° = φ − 1` and `2cos 144° = −φ`.

Here we prove:
* `2cos 72° = φ − 1` is a root of `x² + x − 1`, the minimal polynomial of
  `2cos(2π/5)`. This is a consistency check on the input value.
* the squared chords of the side (72°) and the diagonal (144°) satisfy
  `diagonal² = φ² · side²`.

Not formalized: the trigonometric facts themselves, and the step from equal
squares to equal positive lengths. Both are cited, and both are checked
exactly by the Python kernel (receipt `SGC.PENTAGRAM.PHI`).
-/

namespace SMC.ZPhi

/-- 2·cos 72° in ℤ[φ]. -/
def twoCos72 : ZPhi := phi - 1
/-- 2·cos 144° in ℤ[φ]. -/
def twoCos144 : ZPhi := -phi

/-- 2cos 72° satisfies x² + x − 1 = 0. -/
theorem twoCos72_minpoly : twoCos72 * twoCos72 + twoCos72 - 1 = 0 := by decide

/-- Squared side of the unit-circumradius regular pentagon: 2 − 2cos 72° = 3 − φ. -/
def side2 : ZPhi := 2 - twoCos72
/-- Squared diagonal: 2 − 2cos 144° = 2 + φ. -/
def diag2 : ZPhi := 2 - twoCos144

theorem side2_eq : side2 = ⟨3, -1⟩ := by decide
theorem diag2_eq : diag2 = ⟨2, 1⟩ := by decide

/-- The golden ratio of the pentagon, squared: diagonal² = φ² · side². -/
theorem diag2_eq_phi_sq_side2 : diag2 = phi * phi * side2 := by decide

end SMC.ZPhi
