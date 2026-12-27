/-
E8 has no good cut.

A cut numbers the points of the E8 lattice by flat layers: it is a function f from the points to
the integers with f (x + y) = f x + f y.  A cut is good if every nearest neighbour of a point is
in the same layer or in the next one.  This file proves that the only good cut of E8 is the one
that puts every point in layer 0.  This is part (b) of the theorem in docs/note/e8_note.pdf, for E8.

It uses plain Lean 4 and no library.  Check it with:   lean research/lean/E8Cut.lean
-/

namespace E8

/-! ## The lattice -/

/-- A point of the lattice: whole-number coordinates along eight basic steps `b1`, ..., `b8`. -/
structure Pt where
  (x1 x2 x3 x4 x5 x6 x7 x8 : Int)

theorem Pt.ext' {x y : Pt} (h1 : x.x1 = y.x1) (h2 : x.x2 = y.x2) (h3 : x.x3 = y.x3)
    (h4 : x.x4 = y.x4) (h5 : x.x5 = y.x5) (h6 : x.x6 = y.x6) (h7 : x.x7 = y.x7)
    (h8 : x.x8 = y.x8) : x = y := by
  cases x; cases y; simp_all

def zero : Pt := ⟨0, 0, 0, 0, 0, 0, 0, 0⟩

def add (x y : Pt) : Pt :=
  ⟨x.x1 + y.x1, x.x2 + y.x2, x.x3 + y.x3, x.x4 + y.x4,
   x.x5 + y.x5, x.x6 + y.x6, x.x7 + y.x7, x.x8 + y.x8⟩

def times (n : Int) (x : Pt) : Pt :=
  ⟨n * x.x1, n * x.x2, n * x.x3, n * x.x4, n * x.x5, n * x.x6, n * x.x7, n * x.x8⟩

instance : Add Pt := ⟨add⟩

/-- The inner product.  Every basic step has squared length 2.  Two basic steps have inner product
-1 if they are joined in the E8 diagram, and 0 if not:

    1 - 3 - 4 - 5 - 6 - 7 - 8
            |
            2                      -/
def dot (x y : Pt) : Int :=
  2 * (x.x1 * y.x1) + 2 * (x.x2 * y.x2) + 2 * (x.x3 * y.x3) + 2 * (x.x4 * y.x4)
  + 2 * (x.x5 * y.x5) + 2 * (x.x6 * y.x6) + 2 * (x.x7 * y.x7) + 2 * (x.x8 * y.x8)
  - (x.x1 * y.x3 + x.x3 * y.x1) - (x.x3 * y.x4 + x.x4 * y.x3) - (x.x2 * y.x4 + x.x4 * y.x2)
  - (x.x4 * y.x5 + x.x5 * y.x4) - (x.x5 * y.x6 + x.x6 * y.x5) - (x.x6 * y.x7 + x.x7 * y.x6)
  - (x.x7 * y.x8 + x.x8 * y.x7)

/-- `e` leads from a point to a nearest neighbour.  `nearest` below shows that 2 is the smallest
squared length. -/
def Step (e : Pt) : Prop := dot e e = 2

/-- A numbering of the points by flat layers. -/
def Cut (f : Pt → Int) : Prop := ∀ x y, f (x + y) = f x + f y

/-- Every nearest neighbour is in the same layer or in the next one. -/
def Good (f : Pt → Int) : Prop := ∀ x e, Step e → -1 ≤ f (x + e) - f x ∧ f (x + e) - f x ≤ 1

/-! ## Arithmetic of the inner product -/

theorem add_def (x y : Pt) : x + y = add x y := rfl

theorem dot_add (x y z : Pt) : dot x (y + z) = dot x y + dot x z := by
  simp only [add_def, add, dot, Int.mul_add]; omega

theorem dot_comm (x y : Pt) : dot x y = dot y x := by
  simp only [dot, Int.mul_comm]; omega

theorem dot_sum (x y : Pt) : dot (x + y) (x + y) = dot x x + 2 * dot x y + dot y y := by
  rw [dot_add, dot_comm (x + y) x, dot_comm (x + y) y, dot_add, dot_add, dot_comm y x]; omega

theorem dot_zero (x : Pt) : dot x zero = 0 := by simp [dot, zero]

theorem dot_self (x : Pt) : dot x x =
    2 * (x.x1 * x.x1) + 2 * (x.x2 * x.x2) + 2 * (x.x3 * x.x3) + 2 * (x.x4 * x.x4)
    + 2 * (x.x5 * x.x5) + 2 * (x.x6 * x.x6) + 2 * (x.x7 * x.x7) + 2 * (x.x8 * x.x8)
    - 2 * (x.x1 * x.x3) - 2 * (x.x3 * x.x4) - 2 * (x.x2 * x.x4) - 2 * (x.x4 * x.x5)
    - 2 * (x.x5 * x.x6) - 2 * (x.x6 * x.x7) - 2 * (x.x7 * x.x8) := by
  simp only [dot, Int.mul_comm x.x3 x.x1, Int.mul_comm x.x4 x.x3, Int.mul_comm x.x4 x.x2,
    Int.mul_comm x.x5 x.x4, Int.mul_comm x.x6 x.x5, Int.mul_comm x.x7 x.x6, Int.mul_comm x.x8 x.x7]
  omega

theorem swap (a b c d : Int) : (a * b) * (c * d) = (a * c) * (b * d) := by
  rw [Int.mul_assoc, Int.mul_assoc, Int.mul_left_comm b c d]

theorem square_sub (m n a b : Int) : (m * a - n * b) * (m * a - n * b)
    = (m * m) * (a * a) - 2 * ((m * n) * (a * b)) + (n * n) * (b * b) := by
  rw [Int.sub_mul, Int.mul_sub, Int.mul_sub, swap m a m a, swap m a n b, swap n b m a, swap n b n b,
    Int.mul_comm n m, Int.mul_comm b a]
  omega

theorem square_sub_one (m a b : Int) : (m * a - b) * (m * a - b)
    = (m * m) * (a * a) - 2 * (m * (a * b)) + b * b := by
  have h := square_sub m 1 a b
  simp only [Int.one_mul, Int.mul_one] at h; exact h

/-- Sixty times the squared length, written as a sum of squares. -/
theorem squares (x : Pt) : 60 * dot x x =
    30 * ((2 * x.x1 - x.x3) * (2 * x.x1 - x.x3)) + 10 * ((3 * x.x3 - 2 * x.x4) * (3 * x.x3 - 2 * x.x4))
    + 30 * ((2 * x.x2 - x.x4) * (2 * x.x2 - x.x4)) + 30 * ((2 * x.x8 - x.x7) * (2 * x.x8 - x.x7))
    + 10 * ((3 * x.x7 - 2 * x.x6) * (3 * x.x7 - 2 * x.x6))
    + 5 * ((4 * x.x6 - 3 * x.x5) * (4 * x.x6 - 3 * x.x5))
    + 3 * ((5 * x.x5 - 4 * x.x4) * (5 * x.x5 - 4 * x.x4)) + 2 * (x.x4 * x.x4) := by
  rw [square_sub_one 2 x.x1, square_sub 3 2 x.x3, square_sub_one 2 x.x2, square_sub_one 2 x.x8,
    square_sub 3 2 x.x7, square_sub 4 3 x.x6, square_sub 5 4 x.x5, dot_self,
    Int.mul_comm x.x8 x.x7, Int.mul_comm x.x7 x.x6, Int.mul_comm x.x6 x.x5, Int.mul_comm x.x5 x.x4]
  omega

theorem square_nonneg (a : Int) : 0 ≤ a * a := by
  rcases Int.le_total 0 a with h | h
  · exact Int.mul_nonneg h h
  · exact Int.mul_nonneg_of_nonpos_of_nonpos h h

theorem zero_of_square {a : Int} (h : a * a ≤ 0) : a = 0 := by
  have := square_nonneg a
  rcases Int.mul_eq_zero.mp (show a * a = 0 by omega) with h | h <;> exact h

/-- Only the point 0 has squared length 0 or less. -/
theorem definite {x : Pt} (h : dot x x ≤ 0) : x = zero := by
  have s := squares x
  have p1 := square_nonneg (2 * x.x1 - x.x3)
  have p2 := square_nonneg (3 * x.x3 - 2 * x.x4)
  have p3 := square_nonneg (2 * x.x2 - x.x4)
  have p4 := square_nonneg (2 * x.x8 - x.x7)
  have p5 := square_nonneg (3 * x.x7 - 2 * x.x6)
  have p6 := square_nonneg (4 * x.x6 - 3 * x.x5)
  have p7 := square_nonneg (5 * x.x5 - 4 * x.x4)
  have p8 := square_nonneg x.x4
  have q1 := zero_of_square (a := 2 * x.x1 - x.x3) (by omega)
  have q2 := zero_of_square (a := 3 * x.x3 - 2 * x.x4) (by omega)
  have q3 := zero_of_square (a := 2 * x.x2 - x.x4) (by omega)
  have q4 := zero_of_square (a := 2 * x.x8 - x.x7) (by omega)
  have q5 := zero_of_square (a := 3 * x.x7 - 2 * x.x6) (by omega)
  have q6 := zero_of_square (a := 4 * x.x6 - 3 * x.x5) (by omega)
  have q7 := zero_of_square (a := 5 * x.x5 - 4 * x.x4) (by omega)
  have q8 := zero_of_square (a := x.x4) (by omega)
  apply Pt.ext' <;> simp only [zero] <;> omega

/-! ## This lattice is E8

Even, positive definite, equal to its own dual, eight coordinates: only E8 has all four properties.
(That last statement is a classical theorem.  It is not proved here and nothing below uses it.) -/

theorem even (x : Pt) : ∃ k, dot x x = 2 * k := by
  refine ⟨x.x1 * x.x1 + x.x2 * x.x2 + x.x3 * x.x3 + x.x4 * x.x4 + x.x5 * x.x5 + x.x6 * x.x6
    + x.x7 * x.x7 + x.x8 * x.x8 - x.x1 * x.x3 - x.x3 * x.x4 - x.x2 * x.x4 - x.x4 * x.x5
    - x.x5 * x.x6 - x.x6 * x.x7 - x.x7 * x.x8, ?_⟩
  rw [dot_self]; omega

/-- No point other than 0 is closer to 0 than the points `e` with `Step e`. -/
theorem nearest {x : Pt} (h : x ≠ zero) : 2 ≤ dot x x := by
  obtain ⟨k, hk⟩ := even x
  have : ¬ dot x x ≤ 0 := fun hx => h (definite hx)
  omega

def b1 : Pt := ⟨1, 0, 0, 0, 0, 0, 0, 0⟩
def b2 : Pt := ⟨0, 1, 0, 0, 0, 0, 0, 0⟩
def b3 : Pt := ⟨0, 0, 1, 0, 0, 0, 0, 0⟩
def b4 : Pt := ⟨0, 0, 0, 1, 0, 0, 0, 0⟩
def b5 : Pt := ⟨0, 0, 0, 0, 1, 0, 0, 0⟩
def b6 : Pt := ⟨0, 0, 0, 0, 0, 1, 0, 0⟩
def b7 : Pt := ⟨0, 0, 0, 0, 0, 0, 1, 0⟩
def b8 : Pt := ⟨0, 0, 0, 0, 0, 0, 0, 1⟩

theorem split (x : Pt) : x = times x.x1 b1 + (times x.x2 b2 + (times x.x3 b3 + (times x.x4 b4
    + (times x.x5 b5 + (times x.x6 b6 + (times x.x7 b7 + times x.x8 b8)))))) := by
  apply Pt.ext' <;> simp [add_def, add, times, b1, b2, b3, b4, b5, b6, b7, b8]

theorem times_succ (n : Int) (x : Pt) : times (n + 1) x = times n x + x := by
  apply Pt.ext' <;> simp [add_def, add, times, Int.add_mul]

/-- Induction over the integers, in both directions. -/
theorem int_induction {p : Int → Prop} (z : p 0) (up : ∀ n, p n → p (n + 1))
    (down : ∀ n, p (n + 1) → p n) (n : Int) : p n := by
  have a : ∀ k : Nat, p (k : Int) := by
    intro k
    induction k with
    | zero => exact z
    | succ k ih =>
      have e : ((k + 1 : Nat) : Int) = (k : Int) + 1 := by omega
      rw [e]; exact up _ ih
  have b : ∀ k : Nat, p (-(k : Int)) := by
    intro k
    induction k with
    | zero => exact z
    | succ k ih =>
      apply down
      have e : -((k + 1 : Nat) : Int) + 1 = -(k : Int) := by omega
      rw [e]; exact ih
  rcases Int.le_total 0 n with h | h
  · have e : n = (n.toNat : Int) := by omega
    rw [e]; exact a _
  · have e : n = -((-n).toNat : Int) := by omega
    rw [e]; exact b _

theorem cut_zero {f : Pt → Int} (hf : Cut f) : f zero = 0 := by
  have h := hf zero zero
  have : zero + zero = zero := rfl
  rw [this] at h; omega

theorem cut_times {f : Pt → Int} (hf : Cut f) (x : Pt) (n : Int) : f (times n x) = f x * n := by
  have up : ∀ m : Int, f (times (m + 1) x) = f (times m x) + f x := fun m => by
    rw [times_succ, hf]
  refine int_induction (p := fun n => f (times n x) = f x * n) ?_ ?_ ?_ n
  · have : times 0 x = zero := by simp [times, zero]
    show f (times 0 x) = f x * 0
    rw [this, cut_zero hf, Int.mul_zero]
  · intro m h
    rw [up, h, Int.mul_add]; omega
  · intro m h
    rw [up, Int.mul_add] at h; omega

/-- E8 is its own dual: every cut comes from a point `u` of the lattice. -/
theorem self_dual {f : Pt → Int} (hf : Cut f) : ∃ u, ∀ x, f x = dot u x := by
  refine ⟨⟨
    4 * f b1 + 5 * f b2 + 7 * f b3 + 10 * f b4 + 8 * f b5 + 6 * f b6 + 4 * f b7 + 2 * f b8,
    5 * f b1 + 8 * f b2 + 10 * f b3 + 15 * f b4 + 12 * f b5 + 9 * f b6 + 6 * f b7 + 3 * f b8,
    7 * f b1 + 10 * f b2 + 14 * f b3 + 20 * f b4 + 16 * f b5 + 12 * f b6 + 8 * f b7 + 4 * f b8,
    10 * f b1 + 15 * f b2 + 20 * f b3 + 30 * f b4 + 24 * f b5 + 18 * f b6 + 12 * f b7 + 6 * f b8,
    8 * f b1 + 12 * f b2 + 16 * f b3 + 24 * f b4 + 20 * f b5 + 15 * f b6 + 10 * f b7 + 5 * f b8,
    6 * f b1 + 9 * f b2 + 12 * f b3 + 18 * f b4 + 15 * f b5 + 12 * f b6 + 8 * f b7 + 4 * f b8,
    4 * f b1 + 6 * f b2 + 8 * f b3 + 12 * f b4 + 10 * f b5 + 8 * f b6 + 6 * f b7 + 3 * f b8,
    2 * f b1 + 3 * f b2 + 4 * f b3 + 6 * f b4 + 5 * f b5 + 4 * f b6 + 3 * f b7 + 2 * f b8⟩, ?_⟩
  intro x
  have h : f x = f b1 * x.x1 + (f b2 * x.x2 + (f b3 * x.x3 + (f b4 * x.x4
      + (f b5 * x.x5 + (f b6 * x.x6 + (f b7 * x.x7 + f b8 * x.x8)))))) := by
    have e := congrArg f (split x)
    simp only [hf _ _, cut_times hf] at e
    exact e
  rw [h]
  simp only [dot, Int.add_mul, Int.mul_assoc]
  omega

/-! ## Every point is a sum of steps -/

def Steps (l : List Pt) : Prop := ∀ e, e ∈ l → Step e

def total : List Pt → Pt
  | [] => zero
  | e :: l => e + total l

theorem add_assoc' (x y z : Pt) : (x + y) + z = x + (y + z) := by
  apply Pt.ext' <;> simp only [add_def, add] <;> omega

theorem zero_add' (x : Pt) : zero + x = x := by
  apply Pt.ext' <;> simp only [add_def, add, zero] <;> omega

theorem total_append (l m : List Pt) : total (l ++ m) = total l + total m := by
  induction l with
  | nil => exact (zero_add' _).symm
  | cons e l ih =>
    show e + total (l ++ m) = (e + total l) + total m
    rw [ih, add_assoc']

def IsSum (x : Pt) : Prop := ∃ l, Steps l ∧ total l = x

theorem isSum_add {x y : Pt} (hx : IsSum x) (hy : IsSum y) : IsSum (x + y) := by
  obtain ⟨l, hl, rfl⟩ := hx
  obtain ⟨m, hm, rfl⟩ := hy
  refine ⟨l ++ m, fun e he => ?_, total_append l m⟩
  rcases List.mem_append.mp he with h | h
  · exact hl e h
  · exact hm e h

theorem isSum_step {e : Pt} (h : Step e) : IsSum e := by
  refine ⟨[e], fun a ha => ?_, ?_⟩
  · rw [List.mem_singleton.mp ha]; exact h
  · show e + zero = e
    apply Pt.ext' <;> simp only [add_def, add, zero] <;> omega

theorem step_neg {e : Pt} (h : Step e) : Step (times (-1) e) := by
  have : dot (times (-1) e) (times (-1) e) = dot e e := by
    simp only [dot, times, Int.neg_mul, Int.mul_neg, Int.one_mul, Int.neg_neg]
  exact this.trans h

theorem isSum_times {e : Pt} (h : Step e) (n : Int) : IsSum (times n e) := by
  refine int_induction (p := fun n => IsSum (times n e)) ?_ ?_ ?_ n
  · refine ⟨[], (fun a ha => by cases ha), ?_⟩
    simp [total, times, zero]
  · intro m hm
    rw [times_succ]; exact isSum_add hm (isSum_step h)
  · intro m hm
    have e1 : times m e = times (m + 1) e + times (-1) e := by
      apply Pt.ext' <;> simp only [add_def, add, times, Int.add_mul] <;> omega
    rw [e1]; exact isSum_add hm (isSum_step (step_neg h))

theorem isSum (x : Pt) : IsSum x := by
  rw [split x]
  have s1 : Step b1 := rfl
  have s2 : Step b2 := rfl
  have s3 : Step b3 := rfl
  have s4 : Step b4 := rfl
  have s5 : Step b5 := rfl
  have s6 : Step b6 := rfl
  have s7 : Step b7 := rfl
  have s8 : Step b8 := rfl
  exact isSum_add (isSum_times s1 _) (isSum_add (isSum_times s2 _) (isSum_add (isSum_times s3 _)
    (isSum_add (isSum_times s4 _) (isSum_add (isSum_times s5 _) (isSum_add (isSum_times s6 _)
    (isSum_add (isSum_times s7 _) (isSum_times s8 _)))))))

/-! ## The argument of the note

Write a point `u` as a sum of as few steps as possible.  No two of them have a negative inner
product, because their sum would be a single step or 0, which gives a shorter sum.  So the first
step `e` has inner product at least 2 with `u`. -/

/-- Two steps with a negative inner product add up to a step or to 0. -/
theorem merge {e g : Pt} (he : Step e) (hg : Step g) (h : dot e g < 0) :
    Step (e + g) ∨ e + g = zero := by
  have s := dot_sum e g
  unfold Step at he hg
  by_cases z : e + g = zero
  · exact Or.inr z
  · have := nearest z
    left; unfold Step; omega

/-- Either `e` has inner product at least 0 with the sum of `l`, or `e` can be added to that sum
without using more steps. -/
theorem absorb {e : Pt} (he : Step e) : ∀ l, Steps l →
    0 ≤ dot e (total l) ∨ ∃ m, Steps m ∧ m.length ≤ l.length ∧ total m = e + total l := by
  intro l
  induction l with
  | nil => intro _; left; rw [total, dot_zero]; exact Int.le_refl 0
  | cons g l ih =>
    intro hl
    have hg : Step g := hl g (List.mem_cons_self ..)
    have hl' : Steps l := fun a ha => hl a (List.mem_cons_of_mem _ ha)
    by_cases h : dot e g < 0
    · right
      rcases merge he hg h with s | z
      · refine ⟨(e + g) :: l, ?_, Nat.le_refl _, add_assoc' e g (total l)⟩
        intro a ha
        rcases List.mem_cons.mp ha with r | r
        · rw [r]; exact s
        · exact hl' a r
      · refine ⟨l, hl', Nat.le_succ _, ?_⟩
        show total l = e + (g + total l)
        rw [← add_assoc', z, zero_add']
    · rcases ih hl' with p | ⟨m, hm, len, sum⟩
      · left
        show 0 ≤ dot e (g + total l)
        rw [dot_add]; omega
      · right
        refine ⟨g :: m, ?_, Nat.succ_le_succ len, ?_⟩
        · intro a ha
          rcases List.mem_cons.mp ha with r | r
          · rw [r]; exact hg
          · exact hm a r
        · show g + total m = e + (g + total l)
          rw [sum]
          apply Pt.ext' <;> simp only [add_def, add] <;> omega

theorem bolt_of_sum : ∀ n l, List.length l ≤ n → Steps l → total l ≠ zero →
    ∃ e, Step e ∧ 2 ≤ dot (total l) e := by
  intro n
  induction n with
  | zero =>
    intro l len _ h
    cases l with
    | nil => exact absurd rfl h
    | cons e l => exact absurd len (Nat.not_succ_le_zero _)
  | succ n ih =>
    intro l len hl h
    cases l with
    | nil => exact absurd rfl h
    | cons e l =>
      have he : Step e := hl e (List.mem_cons_self ..)
      have hl' : Steps l := fun a ha => hl a (List.mem_cons_of_mem _ ha)
      rcases absorb he l hl' with p | ⟨m, hm, len', sum⟩
      · refine ⟨e, he, ?_⟩
        show 2 ≤ dot (e + total l) e
        rw [dot_comm, dot_add]; unfold Step at he; omega
      · have t : total (e :: l) = total m := sum.symm
        rw [t] at h ⊢
        exact ih m (Nat.le_trans len' (Nat.le_of_succ_le_succ len)) hm h

/-! ## The results -/

/-- However E8 is cut into numbered layers, some neighbour jumps at least two layers. -/
theorem every_cut_has_a_bolt {f : Pt → Int} (hf : Cut f) {x : Pt} (hx : f x ≠ 0) :
    ∃ e, Step e ∧ 2 ≤ f e := by
  obtain ⟨u, hu⟩ := self_dual hf
  have h : u ≠ zero := by
    intro z
    apply hx
    rw [hu, z, dot_comm, dot_zero]
  obtain ⟨l, hl, sum⟩ := isSum u
  rw [← sum] at h
  obtain ⟨e, he, big⟩ := bolt_of_sum l.length l (Nat.le_refl _) hl h
  refine ⟨e, he, ?_⟩
  rw [hu, ← sum]; exact big

/-- E8 has no good cut, except the one that puts every point in layer 0. -/
theorem no_good_cut {f : Pt → Int} (hf : Cut f) (good : Good f) : ∀ x, f x = 0 := by
  intro x
  by_cases h : f x = 0
  · exact h
  · obtain ⟨e, he, big⟩ := every_cut_has_a_bolt hf h
    have g := (good zero e he).2
    rw [hf] at g; omega

/-! ## A check on the definitions: E7 does have a good cut

E7 is the part of this lattice with `x8 = 0`.  There the seventh coordinate is a good cut. -/

theorem at_most_one {a : Int} (h : a * a ≤ 3) : a ≤ 1 := by
  by_cases c : a ≤ 1
  · exact c
  · have := Int.mul_le_mul_of_nonneg_left (a := 2) (b := a) (c := a) (by omega) (by omega)
    omega

theorem e7_has_a_good_cut :
    Cut (fun x => x.x7)
    ∧ (∀ x e : Pt, x.x8 = 0 → e.x8 = 0 → Step e →
        -1 ≤ (x + e).x7 - x.x7 ∧ (x + e).x7 - x.x7 ≤ 1)
    ∧ ∃ x : Pt, x.x8 = 0 ∧ Step x ∧ x.x7 = 1 := by
  refine ⟨fun _ _ => rfl, ?_, b7, rfl, rfl, rfl⟩
  intro x e _ h8 he
  have j : (x + e).x7 - x.x7 = e.x7 := by
    show x.x7 + e.x7 - x.x7 = e.x7
    omega
  rw [j]
  have s : 60 * dot e e = 30 * ((2 * e.x1 - e.x3) * (2 * e.x1 - e.x3))
      + 10 * ((3 * e.x3 - 2 * e.x4) * (3 * e.x3 - 2 * e.x4))
      + 30 * ((2 * e.x2 - e.x4) * (2 * e.x2 - e.x4))
      + 2 * ((5 * e.x4 - 6 * e.x5) * (5 * e.x4 - 6 * e.x5))
      + 3 * ((4 * e.x5 - 5 * e.x6) * (4 * e.x5 - 5 * e.x6))
      + 5 * ((3 * e.x6 - 4 * e.x7) * (3 * e.x6 - 4 * e.x7)) + 40 * (e.x7 * e.x7) := by
    rw [square_sub_one 2 e.x1, square_sub 3 2 e.x3, square_sub_one 2 e.x2, square_sub 5 6 e.x4,
      square_sub 4 5 e.x5, square_sub 3 4 e.x6, dot_self, h8]
    omega
  have p1 := square_nonneg (2 * e.x1 - e.x3)
  have p2 := square_nonneg (3 * e.x3 - 2 * e.x4)
  have p3 := square_nonneg (2 * e.x2 - e.x4)
  have p4 := square_nonneg (5 * e.x4 - 6 * e.x5)
  have p5 := square_nonneg (4 * e.x5 - 5 * e.x6)
  have p6 := square_nonneg (3 * e.x6 - 4 * e.x7)
  unfold Step at he
  have small : e.x7 * e.x7 ≤ 3 := by omega
  exact ⟨by have := at_most_one (a := -e.x7) (by rw [Int.neg_mul_neg]; exact small); omega,
    at_most_one small⟩

end E8

-- Which axioms the results rest on.  `sorryAx` here would mean an unfinished proof.
#print axioms E8.no_good_cut
#print axioms E8.every_cut_has_a_bolt
#print axioms E8.e7_has_a_good_cut
