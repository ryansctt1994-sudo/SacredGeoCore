/-
Step 1 of the E8 note: the motions that repeat up to a factor.

A wave is a motion in which the point p moves by χ p times a fixed vector u, and the centre of the
sphere around c by χ c times a fixed vector l.  This file proves, for every root lattice that
contains a chain of three steps, that a wave is either a shift of the whole pattern or a slide of
layers, and that E8 has no slides.  This is Step 1 of the proof in docs/note/e8_note.pdf.

The numbers are from any field of characteristic 0, and the complex numbers are one.  E8 is the only
lattice for which the assumptions in `RootLattice` are proved here.

It uses Lean 4 (4.35.0) and the file E8Cut.lean, and no library.  Check it with
    python -m research.lean.check --toolchain DIR
-/
import E8Cut

namespace Waves

open Lean.Grind

set_option linter.unusedSectionVars false
attribute [local instance] Ring.intCast

/-! ## Root lattices -/

/-- What the argument uses about a lattice whose steps are the vectors of squared length 2. -/
class RootLattice (P : Type) extends Add P, Neg P where
  zero : P
  dot : P → P → Int
  add_assoc : ∀ x y z : P, (x + y) + z = x + (y + z)
  add_comm : ∀ x y : P, x + y = y + x
  zero_add : ∀ x : P, zero + x = x
  neg_add : ∀ x : P, -x + x = zero
  dot_add : ∀ x y z : P, dot x (y + z) = dot x y + dot x z
  dot_comm : ∀ x y : P, dot x y = dot y x
  definite : ∀ x : P, dot x x ≤ 0 → x = zero
  /-- Every point is a sum of steps. -/
  generated : ∀ p : P → Prop, p zero → (∀ x e, dot e e = 2 → p x → p (x + e)) → ∀ x, p x
  /-- The steps do not fall into two groups that are orthogonal to each other. -/
  connected : ∀ T : P → Prop, (∀ e f, dot e e = 2 → dot f f = 2 → T e → dot e f ≠ 0 → T f) →
    ∀ e, dot e e = 2 → T e → ∀ f, dot f f = 2 → T f
  /-- Three steps in a chain.  This is where dimension at least 3 comes in. -/
  chain : ∃ a b c : P, dot a a = 2 ∧ dot b b = 2 ∧ dot c c = 2 ∧
    dot a b = -1 ∧ dot b c = -1 ∧ dot a c = 0

open RootLattice

variable {P : Type} [RootLattice P]

def Step (e : P) : Prop := dot e e = 2

theorem dot_zero (x : P) : dot x zero = 0 := by
  have h := dot_add x zero (zero : P)
  rw [zero_add] at h; omega

theorem dot_neg (x y : P) : dot x (-y) = - dot x y := by
  have h := dot_add x (-y) y
  rw [neg_add, dot_zero] at h; omega

theorem add_dot (x y z : P) : dot (x + y) z = dot x z + dot y z := by
  rw [dot_comm, dot_add, dot_comm z x, dot_comm z y]

theorem step_neg {e : P} (h : Step e) : Step (-e) := by
  unfold Step at *; rw [dot_neg, dot_comm, dot_neg]; omega

/-- Two steps with a negative inner product add up to a step or to 0. -/
theorem merge {e f : P} (he : Step e) (hf : Step f) (h : dot e f < 0) :
    Step (e + f) ∨ e + f = zero := by
  unfold Step at *
  have s : dot (e + f) (e + f) = 4 + 2 * dot e f := by
    rw [dot_add, add_dot, add_dot, dot_comm f e]; omega
  by_cases c : dot (e + f) (e + f) ≤ 0
  · exact Or.inr (definite _ c)
  · left; omega

/-- Two steps that are not orthogonal: one of `f`, `-f` can be added to `e`. -/
theorem turn {e f : P} (hf : Step f) (h : dot e f ≠ 0) :
    ∃ g, Step g ∧ dot e g < 0 ∧ (g = f ∨ g = -f) := by
  by_cases c : dot e f < 0
  · exact ⟨f, hf, c, Or.inl rfl⟩
  · exact ⟨-f, step_neg hf, by rw [dot_neg]; omega, Or.inr rfl⟩

/-- Fact 0 of the write-up: any two steps have a common neighbour. -/
theorem common {e f : P} (he : Step e) (hf : Step f) : ∃ g, Step g ∧ dot e g ≠ 0 ∧ dot g f ≠ 0 := by
  refine connected (fun f => ∃ g, Step g ∧ dot e g ≠ 0 ∧ dot g f ≠ 0) ?_ e he
    ⟨e, he, by unfold Step at he; omega, by unfold Step at he; omega⟩ f hf
  intro f k hf hk ⟨g, hg, h1, h2⟩ h3
  by_cases c1 : dot g k = 0
  · by_cases c2 : dot e f = 0
    · obtain ⟨f', hf', neg, which⟩ := turn hf h2
      have k' : dot f' k ≠ 0 := by
        rcases which with r | r <;> rw [r]
        · exact h3
        · rw [dot_comm, dot_neg, dot_comm]; omega
      have e' : dot e f' = 0 := by
        rcases which with r | r <;> rw [r]
        · exact c2
        · rw [dot_neg]; omega
      rcases merge hg hf' neg with s | z
      · exact ⟨g + f', s, by rw [dot_add]; omega, by rw [add_dot]; omega⟩
      · have := add_dot g f' k
        rw [z, dot_comm, dot_zero] at this; omega
    · exact ⟨f, hf, c2, h3⟩
  · exact ⟨g, hg, h1, c1⟩

/-! ## Waves -/

variable {K : Type} [Field K] [IsCharP K 0]

def Additive (U : P → K) : Prop := ∀ x y, U (x + y) = U x + U y

/-- A wave.  `U e` is the inner product of `e` with `u`, and `V e` the one with `l`.  The last line
is equation (1) of the note: every sphere keeps its points, to first order. -/
structure Wave (χ U V : P → K) (r : K) : Prop where
  mult : ∀ x y, χ (x + y) = χ x * χ y
  one : χ zero = 1
  addU : Additive U
  addV : Additive V
  motion : ∀ c e, Step e → χ (c + e) * U e = χ c * V e + χ c * r

theorem map_zero {U : P → K} (h : Additive U) : U zero = 0 := by
  have := h zero zero
  rw [zero_add] at this; grind

theorem map_neg {U : P → K} (h : Additive U) (x : P) : U (-x) = - U x := by
  have := h (-x) x
  rw [neg_add, map_zero h] at this; grind

/-- An additive function that is 0 on all steps is 0. -/
theorem zero_of_steps {U : P → K} (h : Additive U) (s : ∀ e, Step e → U e = 0) : ∀ x, U x = 0 := by
  refine generated _ (map_zero h) ?_
  intro x e he hx
  rw [h, hx, s e he]; grind

section
variable {χ U V : P → K} {r : K}

theorem Wave.at_zero (w : Wave χ U V r) {e : P} (he : Step e) : χ e * U e = V e + r := by
  have := w.motion zero e he
  rw [zero_add, w.one] at this; grind

theorem Wave.inverse (w : Wave χ U V r) (x : P) : χ (-x) * χ x = 1 := by
  rw [← w.mult, neg_add, w.one]

theorem Wave.square (w : Wave χ U V r) {e : P} (he : Step e) : V e * V e - U e * U e = r * r := by
  have h1 := w.at_zero he
  have h2 := w.at_zero (step_neg he)
  have h3 := w.inverse e
  rw [map_neg w.addU, map_neg w.addV] at h2
  grind

/-- Fact 1, for two steps with inner product -1. -/
theorem Wave.near (w : Wave χ U V r) {e f : P} (he : Step e) (hf : Step f) (h : dot e f = -1) :
    2 * (V e * V f - U e * U f) = - (r * r) := by
  have s : Step (e + f) := by
    unfold Step at *; rw [dot_add, add_dot, add_dot, dot_comm f e]; omega
  have h1 := w.square he
  have h2 := w.square hf
  have h3 := w.square s
  rw [w.addU, w.addV] at h3
  grind

/-- Fact 1, for orthogonal steps `e`, `f` with a step `g` between them. -/
theorem Wave.far (w : Wave χ U V r) {e f g : P} (he : Step e) (hf : Step f) (hg : Step g)
    (h : dot e f = 0) (h1 : dot e g = -1) (h2 : dot g f = -1) : V e * V f = U e * U f := by
  have s : Step (e + g) := by
    unfold Step at *; rw [dot_add, add_dot, add_dot, dot_comm g e]; omega
  have a := w.near s hf (by rw [add_dot]; omega)
  have b := w.near hg hf h2
  rw [w.addU, w.addV] at a
  grind

/-- The spheres do not grow: `r = 0`. -/
theorem Wave.no_growth (w : Wave χ U V r) : r = 0 := by
  obtain ⟨a, b, c, ha, hb, hc, ab, bc, ac⟩ := chain (P := P)
  have h1 := w.square ha
  have h2 := w.square hb
  have h3 := w.square hc
  have h4 := w.near ha hb ab
  have h5 := w.near hb hc bc
  have h6 := w.far ha hc hb ac ab bc
  -- the 3 by 3 determinant of V V - U U vanishes, and for a chain of steps it is r^6 / 2
  have det : ∀ x y z p q t : K,
      (x*x - p*p) * ((y*y - q*q) * (z*z - t*t) - (y*z - q*t) * (y*z - q*t))
      - (x*y - p*q) * ((x*y - p*q) * (z*z - t*t) - (y*z - q*t) * (x*z - p*t))
      + (x*z - p*t) * ((x*y - p*q) * (y*z - q*t) - (y*y - q*q) * (x*z - p*t)) = 0 := by
    intros; grind
  have d := det (V a) (V b) (V c) (U a) (U b) (U c)
  have h6' : V a * V c - U a * U c = 0 := by grind
  rw [h1, h2, h3, h6'] at d
  generalize V a * V b - U a * U b = m at *
  generalize V b * V c - U b * U c = n at *
  have six : (r * r) * (r * r) * (r * r) = 0 := by grind
  grind

/-- Two steps that are not orthogonal have `V V = U U`. -/
theorem Wave.beside (w : Wave χ U V r) {e f : P} (he : Step e) (hf : Step f) (h : dot e f ≠ 0) :
    V e * V f = U e * U f := by
  have r0 := w.no_growth
  obtain ⟨g, hg, neg, which⟩ := turn hf h
  have eg : V e * V g = U e * U g := by
    rcases merge he hg neg with s | z
    · have : dot e g = -1 := by
        unfold Step at *; rw [dot_add, add_dot, add_dot, dot_comm g e] at s; omega
      have := w.near he hg this
      grind
    · have a := w.addU e g
      have b := w.addV e g
      rw [z, map_zero w.addU] at a
      rw [z, map_zero w.addV] at b
      have := w.square he
      grind
  rcases which with q | q <;> rw [q] at eg
  · exact eg
  · rw [map_neg w.addU, map_neg w.addV] at eg; grind

end

/-- If `e` has a property `N` that adding a step without it cannot remove, then every step `f` has
a neighbour `g` with that property, and `g` is a neighbour of `e`. -/
theorem reach {N : P → Prop} (n0 : ¬ N zero) (nn : ∀ x, N (-x) → N x)
    (na : ∀ x y, N x → ¬ N y → N (x + y)) {e f : P} (he : Step e) (hf : Step f) (ne : N e) :
    ∃ g, Step g ∧ N g ∧ dot e g ≠ 0 ∧ dot g f ≠ 0 := by
  by_cases c : dot e f = 0
  · obtain ⟨g, hg, h1, h2⟩ := common he hf
    by_cases ng : N g
    · exact ⟨g, hg, ng, h1, h2⟩
    · obtain ⟨g', hg', neg, which⟩ := turn hg h1
      have ng' : ¬ N g' := by
        rcases which with q | q <;> rw [q]
        · exact ng
        · exact fun h => ng (nn g h)
      have h2' : dot g' f ≠ 0 := by
        rcases which with q | q <;> rw [q]
        · exact h2
        · rw [dot_comm, dot_neg, dot_comm]; omega
      have big := na e g' ne ng'
      rcases merge he hg' neg with s | z
      · refine ⟨e + g', s, big, ?_, by rw [add_dot]; omega⟩
        have t := s
        unfold Step at he hg' t
        rw [dot_add, add_dot, add_dot, dot_comm g' e] at t
        rw [dot_add]; omega
      · rw [z] at big; exact absurd big n0
  · exact ⟨e, he, ne, by unfold Step at he; omega, c⟩

theorem reach_map {U : P → K} (h : Additive U) {e f : P} (he : Step e) (hf : Step f) (ne : U e ≠ 0) :
    ∃ g, Step g ∧ U g ≠ 0 ∧ dot e g ≠ 0 ∧ dot g f ≠ 0 := by
  refine reach (N := fun x => U x ≠ 0) ?_ ?_ ?_ he hf ne
  · intro c; exact c (map_zero h)
  · intro x hx; rw [map_neg h] at hx; grind
  · intro x y hx hy; rw [h]; grind

section
variable {χ U V : P → K} {r : K}

/-- `l = u` or `l = -u`. -/
theorem Wave.sign (w : Wave χ U V r) : (∀ x, V x = U x) ∨ (∀ x, V x = - U x) := by
  have r0 := w.no_growth
  by_cases z : ∃ e, Step e ∧ U e ≠ 0
  · obtain ⟨e, he, ne⟩ := z
    have sq := w.square he
    have cases : V e = U e ∨ V e = - U e := by grind
    rcases cases with c | c
    · left
      have : ∀ x, V x - U x = 0 := by
        refine zero_of_steps (fun x y => by rw [w.addU, w.addV]; grind) ?_
        intro f hf
        obtain ⟨g, hg, ng, h1, h2⟩ := reach_map w.addU he hf ne
        have a := w.beside he hg h1
        have b := w.beside hg hf h2
        grind
      intro x; have := this x; grind
    · right
      have : ∀ x, V x + U x = 0 := by
        refine zero_of_steps (fun x y => by rw [w.addU, w.addV]; grind) ?_
        intro f hf
        obtain ⟨g, hg, ng, h1, h2⟩ := reach_map w.addU he hf ne
        have a := w.beside he hg h1
        have b := w.beside hg hf h2
        grind
      intro x; have := this x; grind
  · left
    have u0 : ∀ e, Step e → U e = 0 := fun e he => by
      by_cases c : U e = 0
      · exact c
      · exact absurd ⟨e, he, c⟩ z
    have v0 : ∀ e, Step e → V e = 0 := fun e he => by
      have := w.square he; have := u0 e he; grind
    intro x
    rw [zero_of_steps w.addU u0 x, zero_of_steps w.addV v0 x]

/-- Fact 2, in the form used here: if the factor is the same number 1 or -1 on all steps that `U`
sees, then it is 1 on all other steps. -/
theorem Wave.unseen (w : Wave χ U V r) {s : K} (s1 : s * s = 1)
    (seen : ∀ e, Step e → U e ≠ 0 → χ e = s) {e f : P} (he : Step e) (ne : U e ≠ 0)
    (hf : Step f) (zf : U f = 0) : χ f = 1 := by
  obtain ⟨g, hg, ng, _, h2⟩ := reach_map w.addU he hf ne
  obtain ⟨f', hf', neg, which⟩ := turn hf h2
  have zf' : U f' = 0 := by
    rcases which with q | q <;> rw [q]
    · exact zf
    · rw [map_neg w.addU, zf]; grind
  have sum : U (g + f') ≠ 0 := by rw [w.addU, zf']; grind
  have one : χ f' = 1 := by
    rcases merge hg hf' neg with t | z
    · have a := seen _ t sum
      have b := seen g hg ng
      rw [w.mult, b] at a; grind
    · rw [z, map_zero w.addU] at sum; exact absurd rfl sum
  rcases which with q | q
  · rw [← q]; exact one
  · have := w.inverse f
    rw [← q, one] at this; grind

/-- A factor that is 1 on all steps is 1 everywhere. -/
theorem Wave.one_of_steps (w : Wave χ U V r) (h : ∀ e, Step e → χ e = 1) : ∀ x, χ x = 1 := by
  refine generated _ w.one ?_
  intro x e he hx
  rw [w.mult, hx, h e he]; grind

/-- Fact 3: if the factor is -1 on all steps that `U` sees, then `U` is the same there up to sign. -/
theorem Wave.level (w : Wave χ U V r) (seen : ∀ e, Step e → U e ≠ 0 → χ e = -1) {e f : P}
    (he : Step e) (hf : Step f) (ne : U e ≠ 0) (nf : U f ≠ 0) : U f = U e ∨ U f = - U e := by
  have near : ∀ {e f : P}, Step e → Step f → U e ≠ 0 → U f ≠ 0 → dot e f ≠ 0 →
      U f = U e ∨ U f = - U e := by
    intro e f he hf ne nf h
    obtain ⟨f', hf', neg, which⟩ := turn hf h
    have nf' : U f' ≠ 0 := by
      rcases which with q | q <;> rw [q]
      · exact nf
      · rw [map_neg w.addU]; grind
    have zero_sum : U (e + f') = 0 := by
      rcases merge he hf' neg with t | z
      · by_cases c : U (e + f') = 0
        · exact c
        · have a := seen _ t c
          rw [w.mult, seen e he ne, seen f' hf' nf'] at a; grind
      · rw [z, map_zero w.addU]
    rw [w.addU] at zero_sum
    rcases which with q | q <;> rw [q] at zero_sum
    · grind
    · rw [map_neg w.addU] at zero_sum; grind
  obtain ⟨g, hg, ng, h1, h2⟩ := reach_map w.addU he hf ne
  have a := near he hg ne ng h1
  have b := near hg hf ng nf h2
  grind

end

/-! ## Good cuts and slides -/

/-- A numbering of the points by flat layers. -/
def Cut (f : P → Int) : Prop := ∀ x y, f (x + y) = f x + f y

/-- Every nearest neighbour is in the same layer or in the next one. -/
def Good (f : P → Int) : Prop := ∀ e, Step e → -1 ≤ f e ∧ f e ≤ 1

/-- The factor of a slide: 1 on even layers and -1 on odd layers. -/
def alternate (f : P → Int) (x : P) : K := if f x % 2 = 0 then 1 else -1

theorem cut_zero {f : P → Int} (h : Cut f) : f zero = 0 := by
  have := h zero zero
  rw [zero_add] at this; omega

theorem cut_neg {f : P → Int} (h : Cut f) (x : P) : f (-x) = - f x := by
  have := h (-x) x
  rw [neg_add, cut_zero h] at this; omega

/-- Every good cut gives a wave: even and odd layers slide in opposite directions. -/
theorem slide {f : P → Int} (h : Cut f) (good : Good f) (s : K) :
    Wave (alternate f) (fun x => s * (f x : K)) (fun x => -(s * (f x : K))) 0 := by
  have mult : ∀ x y, (alternate f (x + y) : K) = alternate f x * alternate f y := by
    intro x y
    unfold alternate
    rw [h]
    by_cases a : f x % 2 = 0 <;> by_cases b : f y % 2 = 0
    · rw [ite_eq_left (by omega), ite_eq_left a, ite_eq_left b]; grind
    · rw [ite_eq_right (by omega), ite_eq_left a, ite_eq_right b]; grind
    · rw [ite_eq_right (by omega), ite_eq_right a, ite_eq_left b]; grind
    · rw [ite_eq_left (by omega), ite_eq_right a, ite_eq_right b]; grind
  have add : ∀ x y, s * ((f (x + y) : Int) : K) = s * (f x : K) + s * (f y : K) := by
    intro x y; rw [h, Ring.intCast_add]; grind
  refine ⟨mult, by unfold alternate; rw [cut_zero h]; exact ite_eq_left rfl, add, ?_, ?_⟩
  · intro x y; show -(s * _) = -(s * _) + -(s * _); rw [add]; grind
  · intro c e he
    show alternate f (c + e) * (s * (f e : K)) = alternate f c * -(s * (f e : K)) + alternate f c * 0
    rw [mult]
    have g := good e he
    by_cases z : f e = 0
    · rw [z, Ring.intCast_zero]; grind
    · have : (alternate f e : K) = -1 := by unfold alternate; rw [ite_eq_right (by omega)]
      rw [this]; grind

/-- Moving the whole pattern is a wave, with factor 1. -/
theorem shift {U : P → K} (h : Additive U) : Wave (fun _ => 1) U U 0 := by
  refine ⟨fun _ _ => ?_, rfl, h, h, fun _ _ _ => ?_⟩ <;> grind

/-- **Step 1.**  In every wave the spheres keep their size, and the wave is either a shift of the
whole pattern or the slide of a good cut.  (If `U = 0`, nothing moves.) -/
theorem Wave.shift_or_slide {χ U V : P → K} {r : K} (w : Wave χ U V r) :
    r = 0 ∧
    (((∀ x, V x = U x) ∧ ((∀ x, U x = 0) ∨ ∀ x, χ x = 1)) ∨
     ∃ (f : P → Int) (s : K), Cut f ∧ Good f ∧ s ≠ 0 ∧ (∃ e, Step e ∧ f e ≠ 0) ∧
       (∀ x, U x = s * (f x : K)) ∧ (∀ x, V x = -(s * (f x : K))) ∧ ∀ x, χ x = alternate f x) := by
  have r0 := w.no_growth
  refine ⟨r0, ?_⟩
  by_cases some : ∃ e, Step e ∧ U e ≠ 0
  · obtain ⟨e, he, ne⟩ := some
    rcases w.sign with same | opposite
    · left
      refine ⟨same, Or.inr (w.one_of_steps ?_)⟩
      have seen : ∀ f, Step f → U f ≠ 0 → χ f = 1 := by
        intro f hf nf
        have := w.at_zero hf
        rw [same] at this; grind
      intro f hf
      by_cases c : U f = 0
      · exact w.unseen (s := 1) (by grind) seen he ne hf c
      · exact seen f hf c
    · right
      have seen : ∀ f, Step f → U f ≠ 0 → χ f = -1 := by
        intro f hf nf
        have := w.at_zero hf
        rw [opposite] at this; grind
      -- every value of U is a whole multiple of U e
      have small : ∀ f, Step f → ∃ n : Int, -1 ≤ n ∧ n ≤ 1 ∧ U f = U e * (n : K) := by
        intro f hf
        by_cases c : U f = 0
        · exact ⟨0, by omega, by omega, by rw [c, Ring.intCast_zero]; grind⟩
        · rcases w.level seen he hf ne c with q | q
          · exact ⟨1, by omega, by omega, by rw [q, Ring.intCast_one]; grind⟩
          · exact ⟨-1, by omega, by omega, by rw [q, Ring.intCast_neg, Ring.intCast_one]; grind⟩
      have whole : ∀ x, ∃ n : Int, U x = U e * (n : K) := by
        refine generated _ ⟨0, by rw [map_zero w.addU, Ring.intCast_zero]; grind⟩ ?_
        intro x g hg ⟨n, hn⟩
        obtain ⟨m, _, _, hm⟩ := small g hg
        exact ⟨n + m, by rw [w.addU, hn, hm, Ring.intCast_add]; grind⟩
      have only : ∀ m n : Int, U e * (m : K) = U e * (n : K) → m = n := by
        intro m n h
        have h' : ((m - n : Int) : K) = 0 := by rw [Ring.intCast_sub]; grind
        have := (IsCharP.intCast_eq_zero_iff (α := K) 0 (m - n)).mp h'
        omega
      let f : P → Int := fun x => Classical.choose (whole x)
      have hf : ∀ x, U x = U e * (f x : K) := fun x => Classical.choose_spec (whole x)
      have cut : Cut f := by
        intro x y
        apply only
        rw [← hf, w.addU, hf x, hf y, Ring.intCast_add]; grind
      have good : Good f := by
        intro g hg
        obtain ⟨n, a, b, hn⟩ := small g hg
        have : f g = n := only _ _ (by rw [← hf, hn])
        omega
      have fe : f e ≠ 0 := by
        intro z; have := hf e; rw [z, Ring.intCast_zero] at this; grind
      refine ⟨f, U e, cut, good, ne, ⟨e, he, fe⟩, hf, fun x => by rw [opposite, hf x], ?_⟩
      have alt := slide cut good (U e)
      have onStep : ∀ g, Step g → χ g = alternate f g := by
        intro g hg
        have b := good g hg
        by_cases c : U g = 0
        · have z : f g = 0 := only _ _ (by rw [← hf, c, Ring.intCast_zero]; grind)
          rw [w.unseen (s := -1) (by grind) seen he ne hg c]
          unfold alternate; rw [z]; exact (ite_eq_left rfl).symm
        · have z : f g ≠ 0 := by
            intro z; apply c; rw [hf, z, Ring.intCast_zero]; grind
          rw [seen g hg c]
          unfold alternate; rw [ite_eq_right (by omega)]
      refine generated _ (by rw [w.one, alt.one]) ?_
      intro x g hg hx
      rw [w.mult, alt.mult, hx, onStep g hg]
  · left
    have u0 : ∀ e, Step e → U e = 0 := fun e he => by
      by_cases c : U e = 0
      · exact c
      · exact absurd ⟨e, he, c⟩ some
    have z := zero_of_steps w.addU u0
    rcases w.sign with same | opposite
    · exact ⟨same, Or.inl z⟩
    · exact ⟨fun x => by rw [opposite, z]; grind, Or.inl z⟩

/-- The factor determines the slide: two good cuts whose layers have the same parity everywhere
are equal, or one is the other counted backwards. -/
theorem same_parity {f g : P → Int} (hf : Cut f) (hg : Cut g) (gf : Good f) (gg : Good g)
    (par : ∀ x, f x % 2 = g x % 2) : (∀ x, f x = g x) ∨ (∀ x, f x = - g x) := by
  have zero_all : ∀ w : P → Int, Cut w → (∀ e, Step e → w e = 0) → ∀ x, w x = 0 := by
    intro w hw s
    refine generated _ (cut_zero hw) ?_
    intro x e he hx; rw [hw, hx, s e he]; rfl
  by_cases some : ∃ e, Step e ∧ f e ≠ 0
  · obtain ⟨e, he, ne⟩ := some
    -- if t f - g vanishes at one step that f sees, it vanishes at all steps
    have main : ∀ t : Int, (t = 1 ∨ t = -1) → t * f e = g e → ∀ h, Step h → t * f h = g h := by
      intro t ht te
      have near : ∀ {e h : P}, Step e → Step h → f e ≠ 0 → t * f e = g e → dot e h ≠ 0 →
          t * f h = g h := by
        intro e h he hh ne te d
        obtain ⟨h', hh', neg, which⟩ := turn hh d
        have a1 := gf e he
        have a2 := gg e he
        have b1 := gf h' hh'
        have b2 := gg h' hh'
        have p1 := par e
        have p2 := par h'
        have key : t * f h' = g h' := by
          rcases merge he hh' neg with s | z
          · have c1 := gf _ s
            have c2 := gg _ s
            rw [hf] at c1
            rw [hg] at c2
            rcases ht with q | q <;> subst q <;> omega
          · have c1 := hf e h'
            have c2 := hg e h'
            rw [z, cut_zero hf] at c1
            rw [z, cut_zero hg] at c2
            rcases ht with q | q <;> subst q <;> omega
        rcases which with q | q <;> rw [q] at key
        · exact key
        · rw [cut_neg hf, cut_neg hg] at key
          rcases ht with q | q <;> subst q <;> omega
      intro h hh
      obtain ⟨k, hk, nk, h1, h2⟩ := reach (N := fun x => f x ≠ 0) (fun c => c (cut_zero hf))
        (fun x hx => by rw [cut_neg hf] at hx; omega)
        (fun x y hx hy => by rw [hf]; omega) he hh ne
      exact near hk hh nk (near he hk ne te h1) h2
    have a1 := gf e he
    have a2 := gg e he
    have p := par e
    by_cases c : f e = g e
    · left
      have := zero_all (fun x => f x - g x) (fun x y => by dsimp only; rw [hf, hg]; omega)
        (fun h hh => by have := main 1 (Or.inl rfl) (by omega) h hh; show f h - g h = 0; omega)
      intro x; have := this x; omega
    · right
      have := zero_all (fun x => f x + g x) (fun x y => by dsimp only; rw [hf, hg]; omega)
        (fun h hh => by have := main (-1) (Or.inr rfl) (by omega) h hh; show f h + g h = 0; omega)
      intro x; have := this x; omega
  · left
    have f0 : ∀ e, Step e → f e = 0 := fun e he => by
      by_cases c : f e = 0
      · exact c
      · exact absurd ⟨e, he, c⟩ some
    have g0 : ∀ e, Step e → g e = 0 := fun e he => by
      have := f0 e he; have := gg e he; have := par e; omega
    intro x; rw [zero_all f hf f0, zero_all g hg g0]

/-! ## E8 -/

/-- A step is not orthogonal to all eight basic steps. -/
theorem e8_seen {e : E8.Pt} (he : E8.dot e e = 2) : ∃ b, (b = E8.b1 ∨ b = E8.b2 ∨ b = E8.b3 ∨
    b = E8.b4 ∨ b = E8.b5 ∨ b = E8.b6 ∨ b = E8.b7 ∨ b = E8.b8) ∧ E8.dot e b ≠ 0 := by
  refine Classical.byContradiction fun no => ?_
  have z : ∀ b, (b = E8.b1 ∨ b = E8.b2 ∨ b = E8.b3 ∨ b = E8.b4 ∨
      b = E8.b5 ∨ b = E8.b6 ∨ b = E8.b7 ∨ b = E8.b8) → E8.dot e b = 0 := fun b hb =>
    Classical.byContradiction fun c => no ⟨b, hb, c⟩
  -- so `e` is orthogonal to every multiple and sum of basic steps, and to itself
  have t : ∀ b n, E8.dot e b = 0 → E8.dot e (E8.times n b) = 0 := by
    intro b n h
    have := E8.cut_times (f := E8.dot e) (E8.dot_add e) b n
    rw [this, h, Int.zero_mul]
  have all : ∀ x, E8.dot e x = 0 := by
    intro x
    rw [E8.split x]
    simp only [E8.dot_add]
    rw [t _ _ (z E8.b1 (by simp)), t _ _ (z E8.b2 (by simp)), t _ _ (z E8.b3 (by simp)),
      t _ _ (z E8.b4 (by simp)), t _ _ (z E8.b5 (by simp)), t _ _ (z E8.b6 (by simp)),
      t _ _ (z E8.b7 (by simp)), t _ _ (z E8.b8 (by simp))]
    rfl
  rw [all e] at he; exact absurd he (by decide)

theorem e8_connected (T : E8.Pt → Prop)
    (h : ∀ e f, E8.dot e e = 2 → E8.dot f f = 2 → T e → E8.dot e f ≠ 0 → T f) :
    ∀ e, E8.dot e e = 2 → T e → ∀ f, E8.dot f f = 2 → T f := by
  intro e he te f hf
  have mid : T E8.b4 := by
    obtain ⟨b, hb, nb⟩ := e8_seen he
    have go : ∀ x y, E8.dot x x = 2 → E8.dot y y = 2 → E8.dot x y ≠ 0 → T x → T y :=
      fun x y a b c d => h x y a b d c
    have t3 : T E8.b3 → T E8.b4 := go _ _ rfl rfl (by decide)
    have t5 : T E8.b5 → T E8.b4 := go _ _ rfl rfl (by decide)
    have t6 : T E8.b6 → T E8.b4 := fun t => t5 (go _ _ rfl rfl (by decide) t)
    have t7 : T E8.b7 → T E8.b4 := fun t => t6 (go _ _ rfl rfl (by decide) t)
    rcases hb with q | q | q | q | q | q | q | q <;> subst q <;> have tb := h _ _ he rfl te nb
    · exact t3 (go _ _ rfl rfl (by decide) tb)
    · exact go _ _ rfl rfl (by decide) tb
    · exact t3 tb
    · exact tb
    · exact t5 tb
    · exact t6 tb
    · exact t7 tb
    · exact t7 (go _ _ rfl rfl (by decide) tb)
  obtain ⟨b, hb, nb⟩ := e8_seen hf
  have go : ∀ x y, E8.dot x x = 2 → E8.dot y y = 2 → E8.dot x y ≠ 0 → T x → T y :=
    fun x y a b c d => h x y a b d c
  have t3 : T E8.b3 := go _ _ rfl rfl (by decide) mid
  have t5 : T E8.b5 := go _ _ rfl rfl (by decide) mid
  have t6 : T E8.b6 := go _ _ rfl rfl (by decide) t5
  have t7 : T E8.b7 := go _ _ rfl rfl (by decide) t6
  have last : ∀ b, E8.dot b b = 2 → E8.dot f b ≠ 0 → T b → T f := fun b hb nb tb =>
    go b f hb hf (by rw [E8.dot_comm]; exact nb) tb
  rcases hb with q | q | q | q | q | q | q | q <;> subst q <;> refine last _ rfl nb ?_
  · exact go _ _ rfl rfl (by decide) t3
  · exact go _ _ rfl rfl (by decide) mid
  · exact t3
  · exact mid
  · exact t5
  · exact t6
  · exact t7
  · exact go _ _ rfl rfl (by decide) t7

theorem e8_generated (p : E8.Pt → Prop) (z : p E8.zero)
    (h : ∀ x e, E8.dot e e = 2 → p x → p (x + e)) : ∀ x, p x := by
  intro x
  obtain ⟨l, hl, rfl⟩ := E8.isSum x
  induction l with
  | nil => exact z
  | cons e l ih =>
    have c : E8.total (e :: l) = E8.total l + e := by
      show e + E8.total l = E8.total l + e
      apply E8.Pt.ext' <;> simp only [E8.add_def, E8.add] <;> omega
    rw [c]
    exact h _ e (hl e (List.mem_cons_self ..)) (ih fun a ha => hl a (List.mem_cons_of_mem _ ha))

instance : RootLattice E8.Pt where
  neg := E8.times (-1)
  zero := E8.zero
  dot := E8.dot
  add_assoc := E8.add_assoc'
  add_comm x y := by apply E8.Pt.ext' <;> simp only [E8.add_def, E8.add] <;> omega
  zero_add := E8.zero_add'
  neg_add x := by
    show E8.times (-1) x + x = E8.zero
    apply E8.Pt.ext' <;> simp only [E8.add_def, E8.add, E8.times, E8.zero] <;> omega
  dot_add := E8.dot_add
  dot_comm := E8.dot_comm
  definite _ h := E8.definite h
  generated := e8_generated
  connected := e8_connected
  chain := ⟨E8.b1, E8.b3, E8.b4, rfl, rfl, rfl, rfl, rfl, rfl⟩

/-- **E8.**  The only waves are shifts of the whole pattern: the spheres keep their size, the
centres move with the points, and either nothing moves or every point moves the same way. -/
theorem e8_only_shifts {χ U V : E8.Pt → K} {r : K} (w : Wave χ U V r) :
    r = 0 ∧ (∀ x, V x = U x) ∧ ((∀ x, U x = 0) ∨ ∀ x, χ x = 1) := by
  obtain ⟨r0, h | ⟨f, _, cut, good, _, ⟨e, _, ne⟩, _⟩⟩ := w.shift_or_slide
  · exact ⟨r0, h.1, h.2⟩
  · refine absurd (E8.no_good_cut (f := f) cut ?_ e) ne
    intro x e he
    have := good e he
    rw [show f (x + e) = f x + f e from cut x e]; omega

/-- A check on the definitions: in E7, the part of E8 with `x8 = 0`, a slide does satisfy the
equation of a wave, and it moves something. -/
theorem e7_has_a_slide :
    (∀ c e : E8.Pt, c.x8 = 0 → e.x8 = 0 → E8.Step e →
      (alternate (fun x : E8.Pt => x.x7) (c + e) : K) * (e.x7 : K)
        = alternate (fun x : E8.Pt => x.x7) c * -(e.x7 : K))
    ∧ ∃ e : E8.Pt, e.x8 = 0 ∧ E8.Step e ∧ (e.x7 : K) ≠ 0 := by
  refine ⟨?_, E8.b7, rfl, rfl, ?_⟩
  · intro c e hc h8 he
    have g := E8.e7_has_a_good_cut.2.1 c e hc h8 he
    have a : (c + e).x7 = c.x7 + e.x7 := rfl
    rw [a] at g
    unfold alternate
    show (if (c.x7 + e.x7) % 2 = 0 then (1 : K) else -1) * _ = (if c.x7 % 2 = 0 then (1 : K) else -1) * _
    by_cases z : e.x7 = 0
    · rw [z, Ring.intCast_zero]; grind
    · by_cases p : c.x7 % 2 = 0
      · rw [ite_eq_right (by omega), ite_eq_left p]; grind
      · rw [ite_eq_left (by omega), ite_eq_right p]; grind
  · show ((1 : Int) : K) ≠ 0
    rw [Ring.intCast_one]; grind

/-- The definitions can be used: over the rational numbers E8 has a wave that moves something. -/
theorem e8_has_a_shift : ∃ U : E8.Pt → Rat, Wave (fun _ => 1) U U 0 ∧ U E8.b1 = 2 :=
  ⟨fun x => (E8.dot E8.b1 x : Rat),
    shift (fun x y => by show ((E8.dot _ (x + y) : Int) : Rat) = _; rw [E8.dot_add]; exact Rat.intCast_add _ _),
    rfl⟩

end Waves

#print axioms Waves.Wave.shift_or_slide
#print axioms Waves.slide
#print axioms Waves.same_parity
#print axioms Waves.e8_only_shifts
#print axioms Waves.e7_has_a_slide
#print axioms Waves.e8_has_a_shift
