/-!
# The golden ratio in the exact model ℤ[φ]

Elements are pairs `⟨a, b⟩` standing for `a + b·φ`, with multiplication defined
by the rule `φ² = φ + 1`. This is the same exact representation the SMC witness uses.

Scope: the theorems below are about this concrete model. That it is a
commutative ring isomorphic to ℤ[x]/(x² − x − 1), and that its real embedding
sends φ to (1 + √5)/2, is standard algebra that is *not* formalized here.
No Mathlib; Lean 4 core only.
-/

namespace SMC

structure ZPhi where
  a : Int
  b : Int
deriving DecidableEq, Repr

namespace ZPhi

instance : Add ZPhi := ⟨fun x y => ⟨x.a + y.a, x.b + y.b⟩⟩
instance : Neg ZPhi := ⟨fun x => ⟨-x.a, -x.b⟩⟩
instance : Sub ZPhi := ⟨fun x y => ⟨x.a - y.a, x.b - y.b⟩⟩
/-- `(a + bφ)(c + dφ) = (ac + bd) + (ad + bc + bd)φ`, using `φ² = φ + 1`. -/
instance : Mul ZPhi := ⟨fun x y => ⟨x.a * y.a + x.b * y.b, x.a * y.b + x.b * y.a + x.b * y.b⟩⟩
instance (n : Nat) : OfNat ZPhi n := ⟨⟨(n : Int), 0⟩⟩

/-- The golden ratio φ. -/
def phi : ZPhi := ⟨0, 1⟩

/-- φ² = φ + 1: the defining identity. -/
theorem phi_sq : phi * phi = phi + 1 := by decide

/-- φ is a unit: φ · (φ − 1) = 1, so 1/φ = φ − 1. -/
theorem phi_unit : phi * (phi - 1) = 1 := by decide

def pow (x : ZPhi) : Nat → ZPhi
  | 0 => 1
  | n + 1 => pow x n * x

def fib : Nat → Int
  | 0 => 0
  | 1 => 1
  | n + 2 => fib n + fib (n + 1)

/-- φⁿ⁺¹ = Fₙ + Fₙ₊₁·φ for every n: the Fibonacci numbers are the coordinates of φ's powers. -/
theorem phi_pow (n : Nat) : pow phi (n + 1) = ⟨fib n, fib (n + 1)⟩ := by
  induction n with
  | zero => decide
  | succ k ih =>
    show pow phi (k + 1) * phi = _
    rw [ih]
    show (⟨fib k * 0 + fib (k + 1) * 1, fib k * 1 + fib (k + 1) * 0 + fib (k + 1) * 1⟩ : ZPhi)
      = ⟨fib (k + 1), fib (k + 2)⟩
    have hf : fib (k + 2) = fib k + fib (k + 1) := rfl
    rw [hf]
    congr 1 <;> omega

/-- φ⁴ = 2 + 3φ (used for the inner/outer pentagram scale). -/
theorem phi_pow_four : pow phi 4 = ⟨2, 3⟩ := phi_pow 3

end ZPhi
end SMC
