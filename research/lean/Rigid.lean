/-
The endless E8 Flower cannot bend: every first-order motion is a sphere-preserving motion.

Around every point c of the lattice, take the sphere through the nearest neighbours c + e.  Points
and spheres move, and spheres may grow or shrink, so that every sphere keeps its points to first
order.  `e8_rigid` says that in E8 every such motion comes from the maps that turn all spheres into
spheres (moving, turning, resizing and inverting the whole picture).

This is a direct proof.  It uses neither waves nor limits:

1. Subtract a sphere-preserving motion, so that the middle point and the middle sphere stand still.
2. In E8, opposite neighbours of the middle then have opposite velocities.  One explicit sum of
   equations shows this for one pair of neighbours (`Certificate.lean`), and symmetry for the others.
   This is the only step that needs E8.
3. So the neighbours of the middle only rotate, and the rotation passes from sphere to sphere.

It uses Lean 4 (4.35.0) and no library.  The numbers are from any field of characteristic 0.
-/
import Waves
import Certificate

namespace Rigid

open Lean.Grind Waves RootLattice

set_option linter.unusedSectionVars false
attribute [local instance] Ring.intCast

/-! ## Root lattices: a few more facts -/

section
variable {P : Type} [RootLattice P]

theorem add_zero (x : P) : x + zero = x := by rw [add_comm, zero_add]

theorem add_neg (x : P) : x + -x = zero := by rw [add_comm, neg_add]

theorem cancel (c x : P) : c + (x + -c) = x := by
  rw [add_comm x, ← add_assoc, add_neg, zero_add]

theorem cancel' (c x : P) : c + (-c + x) = x := by rw [← add_assoc, add_neg, zero_add]

theorem eq_neg {x y : P} (h : x + y = zero) : y = -x := by
  have := cancel' x y
  rw [add_comm (-x), ← add_assoc, h, zero_add] at this; exact this.symm

theorem neg_neg (x : P) : -(-x) = x := (eq_neg (neg_add x)).symm

theorem neg_zero : -(zero : P) = zero := (eq_neg (zero_add zero)).symm

theorem neg_dot (x y : P) : dot (-x) y = - dot x y := by rw [dot_comm, dot_neg, dot_comm]

theorem step_add {e f : P} (he : Step e) (hf : Step f) (h : dot e f = -1) : Step (e + f) := by
  unfold Step at *; rw [dot_add, add_dot, add_dot, dot_comm f e]; omega

/-- The inner product of two steps, and what it says if it is not -1, 0 or 1. -/
theorem products {e f : P} (he : Step e) (hf : Step f) :
    f = -e ∨ dot e f = -1 ∨ dot e f = 0 ∨ dot e f = 1 ∨ f = e := by
  have low : ∀ {e f : P}, Step e → Step f → dot e f < 0 → dot e f = -1 ∨ f = -e := by
    intro e f he hf h
    rcases merge he hf h with s | z
    · left; unfold Step at *; rw [dot_add, add_dot, add_dot, dot_comm f e] at s; omega
    · exact Or.inr (eq_neg z)
  by_cases a : dot e f < 0
  · rcases low he hf a with b | b
    · exact Or.inr (Or.inl b)
    · exact Or.inl b
  · by_cases z : dot e f = 0
    · exact Or.inr (Or.inr (Or.inl z))
    · rcases low he (step_neg hf) (by rw [dot_neg]; omega) with b | b
      · rw [dot_neg] at b; exact Or.inr (Or.inr (Or.inr (Or.inl (by omega))))
      · right; right; right; right
        rw [← neg_neg f, b, neg_neg]

/-- Two orthogonal steps `e`, `f` have a step `g` between them; the sign of `f` may have to change. -/
theorem between {e f : P} (he : Step e) (hf : Step f) (h : dot e f = 0) :
    ∃ g, Step g ∧ dot e g = -1 ∧ (dot g f = -1 ∨ dot g (-f) = -1) := by
  have key : ∀ g, Step g → dot e g = -1 → dot g f ≠ 0 → (dot g f = -1 ∨ dot g (-f) = -1) := by
    intro g hg h1 h2
    rcases products hg hf with a | a | a | a | a
    · rw [a, dot_neg] at h; omega
    · exact Or.inl a
    · exact absurd a h2
    · right; rw [dot_neg]; omega
    · rw [a] at h; omega
  obtain ⟨g, hg, h1, h2⟩ := common he hf
  rcases products he hg with a | a | a | a | a
  · rw [a, neg_dot] at h2; omega
  · exact ⟨g, hg, a, key g hg a h2⟩
  · exact absurd a h1
  · have b : dot e (-g) = -1 := by rw [dot_neg]; omega
    exact ⟨-g, step_neg hg, b, key _ (step_neg hg) b (by rw [neg_dot]; omega)⟩
  · rw [a] at h2; exact absurd h h2

variable {K : Type} [Field K] [IsCharP K 0]

/-- An additive function that is 0 on the steps `f` with `a . f = -1` is 0. -/
theorem zero_of_near {U : P → K} (hU : Additive U) {a : P} (ha : Step a)
    (h : ∀ f, Step f → dot a f = -1 → U f = 0) : ∀ x, U x = 0 := by
  have plus : ∀ f, Step f → dot a f = 1 → U f = 0 := by
    intro f hf d
    have := h (-f) (step_neg hf) (by rw [dot_neg]; omega)
    rw [map_neg hU] at this; grind
  have orth : ∀ f, Step f → dot a f = 0 → U f = 0 := by
    intro f hf d
    obtain ⟨g, hg, h1, h2 | h2⟩ := between ha hf d
    · have := h _ (step_add hg hf h2) (by rw [dot_add]; omega)
      rw [hU, h g hg h1] at this; grind
    · have := h _ (step_add hg (step_neg hf) h2) (by rw [dot_add, dot_neg]; omega)
      rw [hU, h g hg h1, map_neg hU] at this; grind
  have self : U a = 0 := by
    -- a step next to `a` splits it into two steps
    have : ∃ g, Step g ∧ dot a g = -1 := by
      obtain ⟨b, c, d, hb, hc, hd, bc, cd, bd⟩ := chain (P := P)
      refine Classical.byContradiction fun no => ?_
      have none : ∀ f, Step f → dot a f = 0 ∨ f = a ∨ f = -a := by
        intro f hf
        rcases products ha hf with q | q | q | q | q
        · exact Or.inr (Or.inr q)
        · exact absurd ⟨f, hf, q⟩ no
        · exact Or.inl q
        · exact absurd ⟨-f, step_neg hf, by rw [dot_neg]; omega⟩ no
        · exact Or.inr (Or.inl q)
      have all := connected (fun f => f = a ∨ f = -a) (by
        intro e f _ hf h1 h2
        rcases none f hf with q | q
        · exfalso; apply h2
          rcases h1 with r | r <;> rw [r]
          · exact q
          · rw [neg_dot]; omega
        · exact q) a ha (Or.inl rfl)
      have ha' : dot a a = 2 := ha
      rcases all b hb with p | p <;> rcases all c hc with q | q <;>
        rw [p, q] at bc <;> (try simp only [dot_neg, neg_dot] at bc) <;> omega
    obtain ⟨g, hg, d⟩ := this
    have ha' : dot a a = 2 := ha
    have s := plus _ (step_add ha hg d) (by rw [dot_add]; omega)
    rw [hU, h g hg d] at s; grind
  refine zero_of_steps hU ?_
  intro f hf
  rcases products ha hf with q | q | q | q | q
  · rw [q, map_neg hU, self]; grind
  · exact h f hf q
  · exact orth f hf q
  · exact plus f hf q
  · rw [q, self]

/-! ## Motions -/

/-- A first-order motion of the endless Flower.  `W p x` is the inner product of `x` with the velocity
of the point `p`, and `L c x` the one with the velocity of the centre of the sphere around `c`.  `r c`
is the radius of that sphere times the growth of its radius.  The last line is equation (1) of the
note: every sphere keeps its points, to first order. -/
structure Motion (P K : Type) [RootLattice P] [Field K] where
  W : P → P → K
  L : P → P → K
  r : P → K
  addW : ∀ p, Additive (W p)
  addL : ∀ c, Additive (L c)
  keeps : ∀ c e, Step e → W (c + e) e = L c e + r c

/-- The first-order motions of the maps that turn all spheres into spheres: `t` moves the picture, `s`
resizes it, `A` turns it, and `k` belongs to the inversions.  As vectors, the velocity of `p` is
t + s p + A p + 2 (k.p) p - (p.p) k. -/
def SpherePreserving (M : Motion P K) : Prop :=
  ∃ (t k : P → K) (s : K) (A : P → P → K), Additive t ∧ Additive k ∧
    (∀ p, Additive (A p)) ∧ (∀ x, Additive fun p => A p x) ∧ (∀ p, A p p = 0) ∧
    (∀ p x, M.W p x = t x + s * (dot p x : K) + A p x + 2 * k p * (dot p x : K) - (dot p p : K) * k x) ∧
    (∀ c x, M.L c x = M.W c x + 2 * k x) ∧ ∀ c, M.r c = 2 * s + 4 * k c

theorem cast_add (a b : Int) : ((a + b : Int) : K) = (a : K) + (b : K) := Ring.intCast_add a b

theorem cast_two : ((2 : Int) : K) = 2 := by
  have : (2 : Int) = 1 + 1 := rfl
  rw [this, cast_add, Ring.intCast_one]; grind

theorem dot_expand (c e : P) (he : Step e) : dot (c + e) (c + e) = dot c c + (dot c e + dot c e) + 2 := by
  unfold Step at he; rw [dot_add, add_dot, add_dot, dot_comm e c]; omega

/-- The sphere-preserving motion with given `t`, `k` and `s`, and no turning. -/
def basic (t k : P → K) (s : K) (ht : Additive t) (hk : Additive k) : Motion P K where
  W p x := t x + s * (dot p x : K) + 2 * k p * (dot p x : K) - (dot p p : K) * k x
  L p x := t x + s * (dot p x : K) + 2 * k p * (dot p x : K) - (dot p p : K) * k x + 2 * k x
  r p := 2 * s + 4 * k p
  addW p x y := by dsimp only; rw [ht, hk, dot_add, cast_add]; grind
  addL p x y := by dsimp only; rw [ht, hk, dot_add, cast_add]; grind
  keeps c e he := by
    rw [dot_expand c e he, add_dot, show dot e e = 2 from he, hk]
    simp only [cast_add, cast_two]; grind

/-- A check on the definitions: every choice of `t`, `k`, `s`, `A` does give a motion. -/
theorem all_occur (t k : P → K) (s : K) (A : P → P → K) (ht : Additive t) (hk : Additive k)
    (hA : ∀ p, Additive (A p)) (hA' : ∀ x, Additive fun p => A p x) (h0 : ∀ p, A p p = 0) :
    ∃ M : Motion P K, SpherePreserving M ∧ ∀ p x, M.W p x =
      t x + s * (dot p x : K) + A p x + 2 * k p * (dot p x : K) - (dot p p : K) * k x := by
  let B := basic t k s ht hk
  refine ⟨⟨fun p x => B.W p x + A p x, fun p x => B.L p x + A p x, B.r, ?_, ?_, ?_⟩,
    ⟨t, k, s, A, ht, hk, hA, hA', h0, ?_, ?_, fun _ => rfl⟩, ?_⟩
  · intro p x y; show B.W p (x + y) + A p (x + y) = _; rw [B.addW, hA]; grind
  · intro p x y; show B.L p (x + y) + A p (x + y) = _; rw [B.addL, hA]; grind
  · intro c e he
    show B.W (c + e) e + A (c + e) e = B.L c e + A c e + B.r c
    rw [B.keeps c e he, show A (c + e) e = A c e + A e e from hA' e c e, h0]; grind
  · intro p x; show B.W p x + A p x = _; simp only [B, basic]; grind
  · intro p x; show B.L p x + A p x = B.W p x + A p x + _; simp only [B, basic]; grind
  · intro p x; show B.W p x + A p x = _; simp only [B, basic]; grind

/-- A second check: a lattice with a good cut has a motion that is not sphere-preserving, in which the
layers slide.  So the theorem below would be false without step 2. -/
theorem good_cut_bends {f : P → Int} (h : Cut f) (good : Good f) {y : P} (hy : f y ≠ 0) :
    ∃ M : Motion P K, (∀ p x, M.W p x = alternate f p * (f x : K)) ∧ ¬ SpherePreserving M := by
  have w := slide (K := K) h good 1
  have add : ∀ p, Additive fun x => alternate f p * (f x : K) := by
    intro p x y; show alternate f p * ((f (x + y) : Int) : K) = _; rw [h, cast_add]; grind
  refine ⟨⟨fun p x => alternate f p * (f x : K), fun p x => -(alternate f p * (f x : K)), fun _ => 0,
    add, ?_, ?_⟩, fun _ _ => rfl, ?_⟩
  · intro p x y
    have := add p x y
    show -(alternate f p * ((f (x + y) : Int) : K)) = _ + _
    grind
  · intro c e he
    have := w.motion c e he
    show alternate f (c + e) * (f e : K) = -(alternate f c * (f e : K)) + 0
    grind
  · intro ⟨_, k, s, _, _, hk, _, _, _, _, hL, hr⟩
    have a : -(alternate f zero * (f y : K)) = alternate f zero * (f y : K) + 2 * k y := hL zero y
    have b : (0 : K) = 2 * s + 4 * k zero := hr zero
    have c : (0 : K) = 2 * s + 4 * k y := hr y
    have z : (alternate f zero : K) = 1 := by unfold alternate; rw [cut_zero h]; exact ite_eq_left rfl
    have : (f y : K) = 0 := by rw [map_zero hk] at b; rw [z] at a; grind
    exact hy (by have := (IsCharP.intCast_eq_zero_iff (α := K) 0 (f y)).mp this; omega)

/-- The middle point and the middle sphere stand still. -/
structure Still (M : Motion P K) : Prop where
  W0 : ∀ x, M.W zero x = 0
  L0 : ∀ x, M.L zero x = 0
  r0 : M.r zero = 0

/-- Opposite neighbours of the middle have opposite velocities. -/
def Odd (M : Motion P K) : Prop := ∀ e, Step e → ∀ x, M.W e x + M.W (-e) x = 0

/-! ## The neighbours of the middle only rotate -/

section
variable {M : Motion P K}

theorem Still.self (st : Still M) {e : P} (he : Step e) : M.W e e = 0 := by
  have := M.keeps zero e he
  rw [zero_add, st.L0, st.r0] at this; grind

theorem Still.grow (st : Still M) {c : P} (hc : Step c) : M.r c = M.L c c := by
  have := M.keeps c (-c) (step_neg hc)
  rw [add_neg, st.W0, map_neg (M.addL c)] at this; grind

theorem Still.near (st : Still M) {c f : P} (hc : Step c) (hf : Step f) (d : dot c f = 1) :
    M.L c f = - M.W f c := by
  have s : Step (f + -c) := step_add hf (step_neg hc) (by rw [dot_neg, dot_comm]; omega)
  have h := M.keeps c _ s
  rw [cancel, M.addW, M.addL, map_neg (M.addW f), map_neg (M.addL c), st.self hf, st.grow hc] at h
  grind

theorem Still.near' (st : Still M) (odd : Odd M) {c f : P} (hc : Step c) (hf : Step f)
    (d : dot c f = -1) : M.L c f = - M.W f c := by
  have h := st.near hc (step_neg hf) (by rw [dot_neg]; omega)
  have := odd f hf c
  rw [map_neg (M.addL c)] at h; grind

theorem Still.L_neg (st : Still M) (odd : Odd M) {c : P} (hc : Step c) (x : P) :
    M.L (-c) x = - M.L c x := by
  have := zero_of_near (U := fun x => M.L (-c) x + M.L c x)
    (fun x y => by show M.L (-c) (x + y) + M.L c (x + y) = _; rw [M.addL, M.addL]; grind) hc
    (fun f hf d => by
      show M.L (-c) f + M.L c f = 0
      rw [st.near (step_neg hc) hf (by rw [neg_dot]; omega), st.near' odd hc hf d,
        map_neg (M.addW f)]; grind) x
  have t : M.L (-c) x + M.L c x = 0 := this
  grind

theorem Still.r_neg (st : Still M) (odd : Odd M) {c : P} (hc : Step c) : M.r (-c) = M.r c := by
  rw [st.grow hc, st.grow (step_neg hc), st.L_neg odd hc, map_neg (M.addL c)]; grind

theorem Still.triangle (st : Still M) (odd : Odd M) {a b : P} (ha : Step a) (hb : Step b)
    (d : dot a b = -1) : M.r a + M.r b + M.r (a + b) = 0 := by
  have hs := step_add ha hb d
  have ha' : dot a a = 2 := ha
  have hb' : dot b b = 2 := hb
  have d' : dot b a = -1 := by rw [dot_comm]; exact d
  have h1 := st.near ha hs (by rw [dot_add]; omega)
  have h2 := st.near hb hs (by rw [dot_add]; omega)
  have h3 := st.near hs ha (by rw [add_dot]; omega)
  have h4 := st.near hs hb (by rw [add_dot]; omega)
  have h5 := st.near' odd ha hb d
  have h6 := st.near' odd hb ha d'
  have h7 := st.self hs
  rw [st.grow ha, st.grow hb, st.grow hs]
  rw [M.addL] at h1 h2
  rw [M.addW] at h3 h4 h7
  rw [M.addL]
  have := st.self ha
  have := st.self hb
  grind

/-- Three steps in a chain: the outer two grow alike. -/
theorem Still.outer (st : Still M) (odd : Odd M) {a g c : P} (ha : Step a) (hg : Step g) (hc : Step c)
    (h1 : dot a g = -1) (h2 : dot g c = -1) (h3 : dot a c = 0) : M.r a = M.r c := by
  have t1 := st.triangle odd ha hg h1
  have t2 := st.triangle odd hg hc h2
  have t3 := st.triangle odd (step_add ha hg h1) hc (by rw [add_dot]; omega)
  have t4 := st.triangle odd ha (step_add hg hc h2) (by rw [dot_add]; omega)
  rw [add_assoc] at t3
  grind

theorem Still.orthogonal (st : Still M) (odd : Odd M) {a c : P} (ha : Step a) (hc : Step c)
    (h : dot a c = 0) : M.r a = M.r c := by
  obtain ⟨g, hg, h1, h2 | h2⟩ := between ha hc h
  · exact st.outer odd ha hg hc h1 h2 h
  · rw [← st.r_neg odd hc]
    exact st.outer odd ha hg (step_neg hc) h1 h2 (by rw [dot_neg]; omega)

/-- Two steps with inner product -1 and a third one orthogonal to both. -/
def Room (P : Type) [RootLattice P] : Prop := ∃ a b c : P, Step a ∧ Step b ∧ Step c ∧
  dot a b = -1 ∧ dot a c = 0 ∧ dot b c = 0

/-- The neighbouring spheres do not grow. -/
theorem Still.no_growth (st : Still M) (odd : Odd M) (room : Room P) {e : P} (he : Step e) :
    M.r e = 0 := by
  obtain ⟨a, b, c, ha, hb, hc, ab, ac, bc⟩ := room
  have hs := step_add ha hb ab
  have h1 := st.orthogonal odd ha hc ac
  have h2 := st.orthogonal odd hb hc bc
  have h3 := st.orthogonal odd hs hc (by rw [add_dot]; omega)
  have t := st.triangle odd ha hb ab
  have za : M.r a = 0 := by grind
  have zb : M.r b = 0 := by grind
  have zs : M.r (a + b) = 0 := by grind
  rcases products ha he with p | p | p | p | p
  · rw [p, st.r_neg odd ha, za]
  · rcases products hb he with q | q | q | q | q
    · rw [q, st.r_neg odd hb, zb]
    · have : e = -(a + b) := by
        rcases products hs he with u | u | u | u | u
        · exact u
        · rw [add_dot] at u; omega
        · rw [add_dot] at u; omega
        · rw [add_dot] at u; omega
        · rw [u, dot_add] at p; have : dot a a = 2 := ha; omega
      rw [this, st.r_neg odd hs, zs]
    · rw [← st.orthogonal odd hb he q, zb]
    · rw [← st.orthogonal odd hs he (by rw [add_dot]; omega), zs]
    · rw [q, zb]
  · rw [← st.orthogonal odd ha he p, za]
  · rcases products hb he with q | q | q | q | q
    · rw [q, st.r_neg odd hb, zb]
    · rw [← st.orthogonal odd hs he (by rw [add_dot]; omega), zs]
    · rw [← st.orthogonal odd hb he q, zb]
    · have : e = a + b := by
        rcases products hs he with u | u | u | u | u
        · rw [u, dot_neg, dot_add] at p; have : dot a a = 2 := ha; omega
        · rw [add_dot] at u; omega
        · rw [add_dot] at u; omega
        · rw [add_dot] at u; omega
        · exact u
      rw [this, zs]
    · rw [q, zb]
  · rw [p, za]

/-- Each neighbouring sphere moves along with its centre. -/
theorem Still.along (st : Still M) (odd : Odd M) (room : Room P) {a : P} (ha : Step a) (x : P) :
    M.L a x = M.W a x := by
  have := zero_of_near (U := fun x => M.L a x - M.W a x)
    (fun x y => by show M.L a (x + y) - M.W a (x + y) = _; rw [M.addL, M.addW]; grind) ha
    (fun b hb d => by
      show M.L a b - M.W a b = 0
      have hs := step_add ha hb d
      have ha' : dot a a = 2 := ha
      have hb' : dot b b = 2 := hb
      have h1 := st.near ha hs (by rw [dot_add]; omega)
      have h2 := st.near hb hs (by rw [dot_add, dot_comm b a]; omega)
      have h3 := st.near hs ha (by rw [add_dot, dot_comm b a]; omega)
      have h4 := st.near hs hb (by rw [add_dot]; omega)
      have h5 := st.near' odd ha hb d
      have h6 := st.near' odd hb ha (by rw [dot_comm]; exact d)
      have s1 := st.self ha
      have s2 := st.self hb
      have s3 := st.self hs
      have g1 := st.grow ha
      have g2 := st.grow hb
      have g3 := st.grow hs
      rw [st.no_growth odd room ha] at g1
      rw [st.no_growth odd room hb] at g2
      rw [st.no_growth odd room hs] at g3
      rw [M.addL] at h1 h2 g3
      rw [M.addW] at h3 h4 s3
      grind) x
  have t : M.L a x - M.W a x = 0 := this
  grind

/-- The velocities of the neighbours are those of a rotation. -/
theorem Still.turns (st : Still M) (odd : Odd M) (room : Room P) {e f : P} (he : Step e)
    (hf : Step f) : M.W e f = - M.W f e := by
  -- the value at the point `a + c` does not depend on how it is written as a sum
  have corner : ∀ {a c : P}, Step a → Step c → dot a c = 0 →
      M.W (a + c) (a + c) = M.W a c + M.W c a := by
    intro a c ha hc _
    have h1 := M.keeps a c hc
    have h2 := M.keeps c a ha
    rw [add_comm c a] at h2
    rw [st.no_growth odd room ha, st.along odd room ha] at h1
    rw [st.no_growth odd room hc, st.along odd room hc] at h2
    rw [M.addW]; grind
  have orth : ∀ {a g c : P}, Step a → Step g → Step c → dot a g = -1 → dot g c = -1 → dot a c = 0 →
      M.W a c + M.W c a = 0 := by
    intro a g c ha hg hc h1 h2 h3
    have ha' : dot a a = 2 := ha
    have hg' : dot g g = 2 := hg
    have hc' : dot c c = 2 := hc
    have h1' : dot g a = -1 := by rw [dot_comm]; exact h1
    have h2' : dot c g = -1 := by rw [dot_comm]; exact h2
    have h3' : dot c a = 0 := by rw [dot_comm]; exact h3
    have hag := step_add ha hg h1
    have hcg := step_add hc hg h2'
    have hh : Step (a + (g + c)) := step_add ha (step_add hg hc h2) (by rw [dot_add]; omega)
    have e1 : a + c = -g + (a + (g + c)) := by
      rw [add_comm (-g), add_comm g c, ← add_assoc, add_assoc, add_neg, add_zero]
    have e2 : a + -c = (a + g) + -(c + g) := by
      have n : -(c + g) = -g + -c := by
        refine (eq_neg ?_).symm
        rw [add_assoc, cancel', add_neg]
      rw [n, add_assoc, cancel']
    have e3 : (a + g) + (c + g) = g + (a + (g + c)) := by
      rw [add_comm a g, add_assoc, add_comm c g]
    have c1 := corner ha hc h3
    have c2 := corner (step_neg hg) hh (by rw [neg_dot, dot_add, dot_add]; omega)
    have c3 := corner ha (step_neg hc) (by rw [dot_neg]; omega)
    have c4 := corner hag (step_neg hcg) (by rw [dot_neg, dot_add, add_dot, add_dot]; omega)
    have c5 := corner hag hcg (by rw [dot_add, add_dot, add_dot]; omega)
    have c6 := corner hg hh (by rw [dot_add, dot_add]; omega)
    rw [e1] at c1
    rw [e2] at c3
    rw [e3] at c5
    have o1 := odd g hg (a + (g + c))
    have o2 := odd c hc a
    have o3 := odd (c + g) hcg (a + g)
    rw [map_neg (M.addW _)] at c2 c3 c4
    grind
  rcases products he hf with p | p | p | p | p
  · have := odd e he e
    rw [p, map_neg (M.addW _)]; have := st.self he; grind
  · rw [← st.along odd room he, st.near' odd he hf p]
  · obtain ⟨g, hg, h1, h2 | h2⟩ := between he hf p
    · have := orth he hg hf h1 h2 p; grind
    · have h := orth he hg (step_neg hf) h1 h2 (by rw [dot_neg]; omega)
      have := odd f hf e
      rw [map_neg (M.addW _)] at h; grind
  · rw [← st.along odd room he, st.near he hf p]
  · rw [p, st.self he]; grind

/-- An additive family of velocities at the neighbours. -/
theorem Still.sum (st : Still M) (odd : Odd M) (room : Room P) {a b : P} (ha : Step a) (hb : Step b)
    (d : dot a b = -1) (x : P) : M.W (a + b) x = M.W a x + M.W b x := by
  have := zero_of_steps (U := fun x => M.W (a + b) x - M.W a x - M.W b x)
    (fun x y => by
      show M.W (a + b) (x + y) - M.W a (x + y) - M.W b (x + y) = _
      rw [M.addW, M.addW, M.addW]; grind)
    (fun f hf => by
      show M.W (a + b) f - M.W a f - M.W b f = 0
      rw [st.turns odd room (step_add ha hb d) hf, st.turns odd room ha hf, st.turns odd room hb hf,
        M.addW]; grind) x
  have t : M.W (a + b) x - M.W a x - M.W b x = 0 := this
  grind

end

/-! ## From sphere to sphere -/

/-- The same motion seen from the point `c`, which is made to stand still. -/
def Motion.from (M : Motion P K) (c : P) : Motion P K where
  W p x := M.W (c + p) x - M.W c x
  L p x := M.L (c + p) x - M.W c x
  r p := M.r (c + p)
  addW p x y := by dsimp only; rw [M.addW, M.addW]; grind
  addL p x y := by dsimp only; rw [M.addL, M.addW]; grind
  keeps q e he := by
    have := M.keeps (c + q) e he
    rw [add_assoc] at this; rw [this]; grind

/-- What is known about the motion near a point `c` once the rotation has reached it. -/
def Reached (M : Motion P K) (c : P) : Prop :=
  M.r c = 0 ∧ (∀ x, M.L c x = M.W c x) ∧ ∀ e, Step e → ∀ x, M.W (c + e) x = M.W c x + M.W e x

/-- The one property that depends on the lattice. -/
def AlwaysOdd (P K : Type) [RootLattice P] [Field K] : Prop := ∀ M : Motion P K, Still M → Odd M

theorem spread (always : AlwaysOdd P K) (room : Room P) {M : Motion P K} (st : Still M) :
    ∀ c, Reached M c := by
  have odd := always M st
  refine generated _ ?_ ?_
  · refine ⟨st.r0, fun x => by rw [st.L0, st.W0], fun e _ x => ?_⟩
    rw [zero_add, st.W0]; grind
  · intro c a ha ⟨_, _, reach⟩
    have ha' : dot a a = 2 := ha
    -- the points that the spheres around `c` and `c + a` share
    have shared : ∀ e, Step e → dot a e = -1 → ∀ x, M.W (c + a + e) x = M.W (c + a) x + M.W e x := by
      intro e he d x
      rw [add_assoc, reach _ (step_add ha he d), reach a ha, st.sum odd room ha he d]; grind
    have back : ∀ x, M.W (c + a + -a) x = M.W (c + a) x + M.W (-a) x := by
      intro x
      have := odd a ha x
      rw [add_assoc, add_neg, add_zero, reach a ha]; grind
    have eq1 : ∀ e, Step e → dot a e = -1 → M.L (c + a) e - M.W (c + a) e + M.r (c + a) = 0 := by
      intro e he d
      have := M.keeps (c + a) e he
      rw [shared e he d, st.self he] at this; grind
    have eq2 : M.L (c + a) a - M.W (c + a) a = M.r (c + a) := by
      have h := M.keeps (c + a) (-a) (step_neg ha)
      rw [back, st.self (step_neg ha), map_neg (M.addW _), map_neg (M.addL _)] at h; grind
    have still : M.r (c + a) = 0 := by
      refine Classical.byContradiction fun ne => ?_
      by_cases ex : ∃ e, Step e ∧ dot a e = -1
      · obtain ⟨e, he, d⟩ := ex
        have h1 := eq1 e he d
        have h2 := eq1 (-(a + e)) (step_neg (step_add ha he d)) (by rw [dot_neg, dot_add]; omega)
        rw [map_neg (M.addW _), map_neg (M.addL _), M.addW, M.addL] at h2
        grind
      · -- impossible, because then every additive function would be 0
        have := zero_of_near (U := fun x => M.L (c + a) x - M.W (c + a) x)
          (fun x y => by
            show M.L (c + a) (x + y) - M.W (c + a) (x + y) = _
            rw [M.addL, M.addW]; grind) ha (fun f hf d => absurd ⟨f, hf, d⟩ ex) a
        have t : M.L (c + a) a - M.W (c + a) a = 0 := this
        grind
    have along : ∀ x, M.L (c + a) x = M.W (c + a) x := by
      intro x
      have := zero_of_near (U := fun x => M.L (c + a) x - M.W (c + a) x)
        (fun x y => by
          show M.L (c + a) (x + y) - M.W (c + a) (x + y) = _
          rw [M.addL, M.addW]; grind) ha
        (fun e he d => by
          show M.L (c + a) e - M.W (c + a) e = 0
          have := eq1 e he d; grind) x
      have t : M.L (c + a) x - M.W (c + a) x = 0 := this
      grind
    refine ⟨still, along, ?_⟩
    -- seen from `c + a` the motion is a rotation too, and it is the same one
    have st' : Still (M.from (c + a)) := by
      refine ⟨fun x => ?_, fun x => ?_, ?_⟩
      · show M.W (c + a + zero) x - _ = 0; rw [add_zero]; grind
      · show M.L (c + a + zero) x - _ = 0; rw [add_zero, along]; grind
      · show M.r (c + a + zero) = 0; rw [add_zero, still]
    have odd' := always _ st'
    have same : ∀ x, Step x → ∀ e, (M.from (c + a)).W x e = M.W x e := by
      intro x hx e
      have := zero_of_near (U := fun e => (M.from (c + a)).W x e - M.W x e)
        (fun y z => by
          show (M.from (c + a)).W x (y + z) - M.W x (y + z) = _
          rw [(M.from (c + a)).addW, M.addW]; grind) ha
        (fun e he d => by
          show (M.from (c + a)).W x e - M.W x e = 0
          rw [st'.turns odd' room hx he, st.turns odd room hx he]
          show -(M.W (c + a + e) x - M.W (c + a) x) - -M.W e x = 0
          rw [shared e he d]; grind) e
      have t : (M.from (c + a)).W x e - M.W x e = 0 := this
      grind
    intro e he x
    have h := same e he x
    have : M.W (c + a + e) x - M.W (c + a) x = M.W e x := h
    grind

/-- A motion that leaves the middle point and the middle sphere still is a rotation. -/
theorem rotation (always : AlwaysOdd P K) (room : Room P) {M : Motion P K} (st : Still M) :
    (∀ x, Additive fun p => M.W p x) ∧ (∀ p, M.W p p = 0) ∧ (∀ c x, M.L c x = M.W c x) ∧
      ∀ c, M.r c = 0 := by
  have reach := spread always room st
  have odd := always M st
  have add : ∀ x, Additive fun p => M.W p x := by
    intro x p q
    show M.W (p + q) x = M.W p x + M.W q x
    refine generated (fun q => M.W (p + q) x = M.W p x + M.W q x) ?_ ?_ q
    · show M.W (p + zero) x = M.W p x + M.W zero x
      rw [add_zero, st.W0]; grind
    · intro q e he hq
      show M.W (p + (q + e)) x = M.W p x + M.W (q + e) x
      rw [← add_assoc, (reach (p + q)).2.2 e he, (reach q).2.2 e he, hq]; grind
  refine ⟨add, ?_, fun c => (reach c).2.1, fun c => (reach c).1⟩
  have cross : ∀ e, Step e → ∀ p, M.W p e + M.W e p = 0 := by
    intro e he
    refine zero_of_steps (fun x y => ?_) (fun f hf => ?_)
    · rw [show M.W (x + y) e = M.W x e + M.W y e from add e x y, M.addW]; grind
    · have := st.turns odd room he hf; grind
  refine generated _ (st.W0 _) ?_
  intro p e he hp
  rw [(reach p).2.2 e he, M.addW, M.addW, hp, st.self he]
  have := cross e he p; grind

/-- The theorem for every root lattice with room in which still motions are odd. -/
theorem rigid_of_odd (always : AlwaysOdd P K) (room : Room P) (M : Motion P K) :
    SpherePreserving M := by
  have hk : Additive fun x => (M.L zero x - M.W zero x) / 2 := fun x y => by
    show (M.L zero (x + y) - M.W zero (x + y)) / 2 = _
    rw [M.addL, M.addW]; grind
  let k : P → K := fun x => (M.L zero x - M.W zero x) / 2
  let B : Motion P K := basic (M.W zero) k (M.r zero / 2) (M.addW zero) hk
  let N : Motion P K := {
    W := fun p x => M.W p x - B.W p x
    L := fun p x => M.L p x - B.L p x
    r := fun p => M.r p - B.r p
    addW := fun p x y => by dsimp only; rw [M.addW, B.addW]; grind
    addL := fun p x y => by dsimp only; rw [M.addL, B.addL]; grind
    keeps := fun c e he => by rw [M.keeps c e he, B.keeps c e he]; grind }
  have k0 : k zero = 0 := map_zero hk
  have d0 : ∀ x : P, dot zero x = 0 := fun x => by rw [dot_comm, dot_zero]
  have B0 : ∀ x, B.W zero x = M.W zero x := by
    intro x; simp only [B, basic, d0, Ring.intCast_zero]; grind
  have st : Still N := by
    refine ⟨fun x => ?_, fun x => ?_, ?_⟩
    · show M.W zero x - B.W zero x = 0; rw [B0]; grind
    · show M.L zero x - (B.W zero x + 2 * k x) = 0; rw [B0]; simp only [k]; grind
    · show M.r zero - (2 * (M.r zero / 2) + 4 * k zero) = 0; rw [k0]; grind
  obtain ⟨h1, h2, h3, h4⟩ := rotation always room st
  refine ⟨M.W zero, k, M.r zero / 2, N.W, M.addW zero, hk, N.addW, h1, h2, ?_, ?_, ?_⟩
  · intro p x; simp only [N, B, basic]; grind
  · intro c x
    have h : M.L c x - (B.W c x + 2 * k x) = M.W c x - B.W c x := h3 c x
    grind
  · intro c
    have h : M.r c - (2 * (M.r zero / 2) + 4 * k c) = 0 := h4 c
    grind

end

/-! ## E8: adding up the certificate -/

section
variable {K : Type} [Field K] [IsCharP K 0]

def same (x y : E8.Pt) : Bool :=
  decide (x.x1 = y.x1) && decide (x.x2 = y.x2) && decide (x.x3 = y.x3) && decide (x.x4 = y.x4)
  && decide (x.x5 = y.x5) && decide (x.x6 = y.x6) && decide (x.x7 = y.x7) && decide (x.x8 = y.x8)

theorem same_eq {x y : E8.Pt} (h : same x y = true) : x = y := by
  simp only [same, Bool.and_eq_true, decide_eq_true_eq] at h
  obtain ⟨⟨⟨⟨⟨⟨⟨h1, h2⟩, h3⟩, h4⟩, h5⟩, h6⟩, h7⟩, h8⟩ := h
  exact E8.Pt.ext' h1 h2 h3 h4 h5 h6 h7 h8

/-- A sum of terms `U p v`, kept as a list of pairs `(p, v)` with different `p`. -/
def put (p v : E8.Pt) : List (E8.Pt × E8.Pt) → List (E8.Pt × E8.Pt)
  | [] => [(p, v)]
  | (q, w) :: l => if same p q then (q, E8.add v w) :: l else (q, w) :: put p v l

def value (U : E8.Pt → E8.Pt → K) : List (E8.Pt × E8.Pt) → K
  | [] => 0
  | (p, v) :: l => U p v + value U l

theorem value_put {U : E8.Pt → E8.Pt → K} (hU : ∀ p, Additive (U p)) (p v : E8.Pt) :
    ∀ l, value U (put p v l) = U p v + value U l := by
  intro l
  induction l with
  | nil => rfl
  | cons a l ih =>
    obtain ⟨q, w⟩ := a
    unfold put
    by_cases h : same p q = true
    · rw [ite_eq_left h, same_eq h]
      show U q (E8.add v w) + value U l = U q v + (U q w + value U l)
      rw [show U q (E8.add v w) = U q v + U q w from hU q v w]; grind
    · rw [ite_eq_right h]
      show U q w + value U (put p v l) = U p v + (U q w + value U l)
      rw [ih]; grind

/-- Every term is 0, or belongs to the middle. -/
def clear (l : List (E8.Pt × E8.Pt)) : Bool := l.all fun a => same a.2 E8.zero || same a.1 E8.zero

theorem value_clear {U : E8.Pt → E8.Pt → K} (hU : ∀ p, Additive (U p)) (h0 : ∀ x, U E8.zero x = 0) :
    ∀ l, clear l = true → value U l = 0 := by
  intro l
  induction l with
  | nil => intro _; rfl
  | cons a l ih =>
    intro h
    obtain ⟨p, v⟩ := a
    simp only [clear, List.all_cons, Bool.and_eq_true, Bool.or_eq_true] at h
    have z : U p v = 0 := by
      rcases h.1 with q | q
      · rw [show v = E8.zero from same_eq q]; exact map_zero (hU p)
      · rw [show p = E8.zero from same_eq q]; exact h0 v
    show U p v + value U l = 0
    rw [z, ih h.2]; grind

/-- The three parts of a sum of equations: the terms with `W`, with `L` and with `r`.  A coefficient
`n` of `r c` is kept as the point `n b1`. -/
structure Sum where
  (w l r : List (E8.Pt × E8.Pt))

def Sum.value (M : Motion E8.Pt K) (s : Sum) : K :=
  Rigid.value M.W s.w - Rigid.value M.L s.l - Rigid.value (fun c x => M.r c * (x.x1 : K)) s.r

/-- Add `v` times the equation of the sphere around `c` and the point `c + g`. -/
def Sum.plus (s : Sum) (c : E8.Pt) (a : Int × E8.Pt) : Sum :=
  ⟨put (E8.add c a.2) (E8.times a.1 a.2) s.w, put c (E8.times a.1 a.2) s.l,
    put c (E8.times a.1 E8.b1) s.r⟩

theorem times_value {U : E8.Pt → K} (hU : Additive U) (x : E8.Pt) (n : Int) :
    U (E8.times n x) = U x * (n : K) := by
  have up : ∀ m : Int, U (E8.times (m + 1) x) = U (E8.times m x) + U x := fun m => by
    rw [E8.times_succ, hU]
  refine E8.int_induction (p := fun n => U (E8.times n x) = U x * (n : K)) ?_ ?_ ?_ n
  · have : E8.times 0 x = zero := by simp [E8.times, zero, E8.zero]
    show U (E8.times 0 x) = U x * ((0 : Int) : K)
    rw [this, map_zero hU, Ring.intCast_zero]; grind
  · intro m h; rw [up, h, cast_add, Ring.intCast_one]; grind
  · intro m h; rw [up, cast_add, Ring.intCast_one] at h; grind

theorem r_additive (M : Motion E8.Pt K) (c : E8.Pt) : Additive fun x : E8.Pt => M.r c * (x.x1 : K) := by
  intro x y
  show M.r c * ((x.x1 + y.x1 : Int) : K) = _
  rw [cast_add]; grind

theorem plus_value (M : Motion E8.Pt K) (s : Sum) (c : E8.Pt) (a : Int × E8.Pt) (h : E8.dot a.2 a.2 = 2) :
    (s.plus c a).value M = s.value M := by
  unfold Sum.plus Sum.value
  dsimp only
  rw [value_put M.addW, value_put M.addL, value_put (r_additive M), times_value (M.addW _),
    times_value (M.addL _)]
  have one : (E8.times a.1 E8.b1).x1 = a.1 := by show a.1 * 1 = a.1; omega
  rw [one, show M.W (E8.add c a.2) a.2 = M.L c a.2 + M.r c from M.keeps c a.2 h]
  grind

/-- Add up all equations of the certificate, or of its mirror image. -/
def sphere (sign : Int) (c : E8.Pt) : List (Int × E8.Pt) → Sum → Sum
  | [], s => s
  | (v, g) :: l, s => sphere sign c l (s.plus (E8.times sign c) (sign * v, E8.times sign g))

def total (sign : Int) : List (E8.Pt × List (Int × E8.Pt)) → Sum → Sum
  | [], s => s
  | (c, l) :: m, s => total sign m (sphere sign c l s)

def allSteps (l : List (E8.Pt × List (Int × E8.Pt))) : Bool :=
  l.all fun a => a.2.all fun b => decide (E8.dot b.2 b.2 = 2)

theorem total_value (M : Motion E8.Pt K) (sign : Int) (hs : sign = 1 ∨ sign = -1) :
    ∀ m s, allSteps m = true → (total sign m s).value M = s.value M := by
  have turn : ∀ g, E8.dot g g = 2 → E8.dot (E8.times sign g) (E8.times sign g) = 2 := by
    intro g hg
    rcases hs with q | q <;> rw [q]
    · have : E8.times 1 g = g := by simp [E8.times]
      rw [this]; exact hg
    · exact E8.step_neg hg
  have one : ∀ c l s, (l.all fun b : Int × E8.Pt => decide (E8.dot b.2 b.2 = 2)) = true →
      (sphere sign c l s).value M = s.value M := by
    intro c l
    induction l with
    | nil => intro s _; rfl
    | cons b l ih =>
      intro s h
      rw [List.all_cons, Bool.and_eq_true, decide_eq_true_eq] at h
      show (sphere sign c l _).value M = _
      exact (ih _ h.2).trans (plus_value M s (E8.times sign c) (sign * b.1, E8.times sign b.2) (turn b.2 h.1))
  intro m
  induction m with
  | nil => intro s _; rfl
  | cons a m ih =>
    intro s h
    simp only [allSteps, List.all_cons, Bool.and_eq_true] at h
    show (total sign m _).value M = _
    rw [ih _ (by simp only [allSteps]; exact h.2), one _ _ _ h.1]

/-- The step called `t` here: 2 b1 + 3 b2 + 4 b3 + 6 b4 + 5 b5 + 4 b6 + 3 b7 + 2 b8. -/
def top : E8.Pt := ⟨2, 3, 4, 6, 5, 4, 3, 2⟩

/-- What the certificate and its mirror image should add up to, with the opposite sign. -/
def start : Sum := ⟨[(top, E8.times (-4) E8.b2), (E8.times (-1) top, E8.times (-4) E8.b2)], [], []⟩

/-- Whether everything in a sum cancels. -/
def Sum.clear (s : Sum) : Bool := Rigid.clear s.w && Rigid.clear s.l && Rigid.clear s.r

theorem start_value (M : Motion E8.Pt K) :
    start.value M = -4 * (M.W top E8.b2 + M.W (-top) E8.b2) := by
  have v : start.value M = (M.W top (E8.times (-4) E8.b2) + (M.W (-top) (E8.times (-4) E8.b2) + 0)) - 0 - 0 := rfl
  have four : ((-4 : Int) : K) = -4 := by
    rw [show (-4 : Int) = -(2 + 2) from rfl, Ring.intCast_neg, cast_add, cast_two]; grind
  rw [v, times_value (M.addW _), times_value (M.addW _), four]; grind

theorem clear_value {M : Motion E8.Pt K} (st : Still M) (s : Sum) (h : s.clear = true) :
    s.value M = 0 := by
  simp only [Sum.clear, Bool.and_eq_true] at h
  unfold Sum.value
  rw [value_clear M.addW st.W0 _ h.1.1, value_clear M.addL st.L0 _ h.1.2,
    value_clear (r_additive M) (fun x => by
      show M.r zero * _ = 0
      rw [st.r0]; grind) _ h.2]
  grind

theorem certificate_steps : allSteps certificate = true := by decide +kernel

/-- The computation: the certificate, its mirror image and `start` add up to nothing. -/
theorem certificate_sum : (total (-1) certificate (total 1 certificate start)).clear = true := by
  decide +kernel

/-- The certificate does not change the value, because each equation adds 0. -/
theorem start_zero {M : Motion E8.Pt K} (st : Still M) : start.value M = 0 :=
  (total_value M 1 (Or.inl rfl) certificate start certificate_steps).symm.trans
    ((total_value M (-1) (Or.inr rfl) certificate _ certificate_steps).symm.trans
      (clear_value st _ certificate_sum))

theorem top_b2 (M : Motion E8.Pt K) (st : Still M) : M.W top E8.b2 + M.W (-top) E8.b2 = 0 := by
  have v := start_zero st
  rw [start_value] at v
  grind

/-! ## E8: symmetry -/

/-- The mirror image of `x` in the mirror orthogonal to the step `s`. -/
def mirror (s x : E8.Pt) : E8.Pt := E8.add x (E8.times (-(E8.dot s x)) s)

theorem mirror_add (s x y : E8.Pt) : mirror s (x + y) = mirror s x + mirror s y := by
  unfold mirror
  rw [E8.dot_add]
  generalize E8.dot s x = m
  generalize E8.dot s y = n
  apply E8.Pt.ext' <;> simp only [E8.add_def, E8.add, E8.times, Int.neg_mul, Int.add_mul] <;> omega

theorem dot_times (x y : E8.Pt) (n : Int) : E8.dot x (E8.times n y) = E8.dot x y * n :=
  E8.cut_times (f := E8.dot x) (E8.dot_add x) y n

theorem mirror_dot {s : E8.Pt} (hs : E8.dot s s = 2) (x y : E8.Pt) :
    E8.dot (mirror s x) (mirror s y) = E8.dot x y := by
  have add1 : ∀ a b c, E8.dot (E8.add a b) c = E8.dot a c + E8.dot b c := fun a b c => add_dot a b c
  have add2 : ∀ a b c, E8.dot a (E8.add b c) = E8.dot a b + E8.dot a c := E8.dot_add
  unfold mirror
  rw [add1, add2, add2, dot_times, E8.dot_comm (E8.times _ s) y, dot_times,
    E8.dot_comm (E8.times _ s) (E8.times _ s), dot_times, E8.dot_comm (E8.times _ s) s, dot_times, hs,
    E8.dot_comm x s, E8.dot_comm y s]
  generalize E8.dot s x = m
  generalize E8.dot s y = n
  have e1 : m * -n = -(m * n) := Int.mul_neg m n
  have e2 : n * -m = -(m * n) := by rw [Int.mul_neg, Int.mul_comm]
  have e3 : 2 * -m * -n = 2 * (m * n) := by rw [Int.mul_assoc, Int.neg_mul_neg]
  have e4 : 2 * -n * -m = 2 * (m * n) := by rw [Int.mul_assoc, Int.neg_mul_neg, Int.mul_comm n m]
  first
    | (rw [e1, e2, e3]; omega)
    | (rw [e1, e2, e4]; omega)
    | (rw [e1, e3]; omega)
    | (rw [e1, e4]; omega)

theorem mirror_neg (s x : E8.Pt) : mirror s (-x) = - mirror s x :=
  eq_neg (by
    rw [← mirror_add, add_neg]
    show mirror s E8.zero = E8.zero
    unfold mirror
    rw [E8.dot_zero]
    apply E8.Pt.ext' <;> simp [E8.add, E8.times, E8.zero])

theorem mirror_mirror {s : E8.Pt} (hs : E8.dot s s = 2) (x : E8.Pt) : mirror s (mirror s x) = x := by
  have d : E8.dot s (mirror s x) = - E8.dot s x := by
    unfold mirror
    rw [show E8.dot s (E8.add x _) = _ from E8.dot_add s x _, dot_times, hs]; omega
  have u : mirror s (mirror s x) = E8.add (mirror s x) (E8.times (-(E8.dot s (mirror s x))) s) := rfl
  rw [u, d]
  unfold mirror
  apply E8.Pt.ext' <;> simp only [E8.add, E8.times, Int.neg_mul, Int.neg_neg] <;> omega

/-- A motion seen in a mirror. -/
def reflect (M : Motion E8.Pt K) (s : E8.Pt) (hs : E8.dot s s = 2) : Motion E8.Pt K where
  W p x := M.W (mirror s p) (mirror s x)
  L p x := M.L (mirror s p) (mirror s x)
  r p := M.r (mirror s p)
  addW p x y := by dsimp only; rw [mirror_add, M.addW]
  addL p x y := by dsimp only; rw [mirror_add, M.addL]
  keeps c e he := by
    rw [mirror_add]
    exact M.keeps _ _ (show E8.dot (mirror s e) (mirror s e) = 2 by rw [mirror_dot hs]; exact he)

/-- Every still motion gives opposite velocities to `e` and `-e`, as far as `x` can see. -/
def OddAt (K : Type) [Field K] (e x : E8.Pt) : Prop :=
  ∀ M : Motion E8.Pt K, Still M → M.W e x + M.W (-e) x = 0

theorem oddAt_mirror {e x : E8.Pt} {s : E8.Pt} (hs : E8.dot s s = 2) (h : OddAt K e x) :
    OddAt K (mirror s e) (mirror s x) := by
  intro M st
  have z : mirror s E8.zero = E8.zero := by
    unfold mirror; rw [E8.dot_zero]
    apply E8.Pt.ext' <;> simp [E8.add, E8.times, E8.zero]
  have := h (reflect M s hs) ⟨fun x => by show M.W (mirror s E8.zero) _ = 0; rw [z]; exact st.W0 _,
    fun x => by show M.L (mirror s E8.zero) _ = 0; rw [z]; exact st.L0 _,
    by show M.r (mirror s E8.zero) = 0; rw [z]; exact st.r0⟩
  rw [← mirror_neg]; exact this

/-- Two mirrors that leave `top` alone carry one basic step to the next. -/
theorem next {a b : E8.Pt} (ha : E8.dot a a = 2) (hb : E8.dot b b = 2) (h : OddAt K top a)
    (e1 : mirror a (mirror b top) = top) (e2 : mirror a (mirror b a) = b) : OddAt K top b := by
  have := oddAt_mirror ha (oddAt_mirror hb h)
  rw [e1, e2] at this; exact this

theorem expand {U : E8.Pt → K} (hU : Additive U) (y : E8.Pt) : U y =
    U E8.b1 * (y.x1 : K) + (U E8.b2 * (y.x2 : K) + (U E8.b3 * (y.x3 : K) + (U E8.b4 * (y.x4 : K)
    + (U E8.b5 * (y.x5 : K) + (U E8.b6 * (y.x6 : K) + (U E8.b7 * (y.x7 : K) + U E8.b8 * (y.x8 : K))))))) := by
  refine (congrArg U (E8.split y)).trans ?_
  rw [hU, hU, hU, hU, hU, hU, hU]
  simp only [times_value hU]

theorem odd_top (x : E8.Pt) : OddAt K top x := by
  have h2 : OddAt K top E8.b2 := top_b2
  have h4 : OddAt K top E8.b4 := next rfl rfl h2 rfl rfl
  have h3 : OddAt K top E8.b3 := next rfl rfl h4 rfl rfl
  have h1 : OddAt K top E8.b1 := next rfl rfl h3 rfl rfl
  have h5 : OddAt K top E8.b5 := next rfl rfl h4 rfl rfl
  have h6 : OddAt K top E8.b6 := next rfl rfl h5 rfl rfl
  have h7 : OddAt K top E8.b7 := next rfl rfl h6 rfl rfl
  intro M st
  have add : Additive fun x => M.W top x + M.W (-top) x := fun x y => by
    dsimp only; rw [M.addW, M.addW]; grind
  have cut : ∀ y, M.W top y + M.W (-top) y = (M.W top E8.b8 + M.W (-top) E8.b8) * (y.x8 : K) := by
    intro y
    have e := expand add y
    rw [e, h1 M st, h2 M st, h3 M st, h4 M st, h5 M st, h6 M st, h7 M st]; grind
  have own := cut top
  have t : Step top := rfl
  have s1 := st.self t
  have s2 := st.self (step_neg t)
  rw [map_neg (M.addW _)] at s2
  rw [show top.x8 = 2 from rfl, cast_two] at own
  have last : M.W top E8.b8 + M.W (-top) E8.b8 = 0 := by grind
  rw [cut x, last]; grind

theorem e8_always_odd : AlwaysOdd E8.Pt K := by
  have all : ∀ e, E8.dot e e = 2 → ∀ x, OddAt K e x := by
    refine e8_connected (fun e => ∀ x, OddAt K e x) ?_ top rfl odd_top
    intro e f he hf h d
    have flip : ∀ {e : E8.Pt}, (∀ x, OddAt K e x) → ∀ x, OddAt K (-e) x := by
      intro e h x M st
      have := h x M st
      rw [neg_neg]; grind
    -- if `e - f` is a step, its mirror takes `e` to `f`
    have move : ∀ {e f : E8.Pt}, Step e → Step f → dot e f = 1 → (∀ x, OddAt K e x) →
        ∀ x, OddAt K f x := by
      intro e f he hf d h x
      have hs : Step (e + -f) := step_add he (step_neg hf) (by rw [dot_neg]; omega)
      have he' : dot e e = 2 := he
      have p : E8.dot (e + -f) e = 1 := by
        show dot (e + -f) e = 1
        rw [add_dot, neg_dot, dot_comm f e]; omega
      have m : mirror (e + -f) e = f := by
        unfold mirror; rw [p]
        show E8.add e (E8.times (-1) (E8.add e (E8.times (-1) f))) = f
        apply E8.Pt.ext' <;> simp only [E8.add, E8.times] <;> omega
      have := oddAt_mirror hs (h (mirror (e + -f) x))
      rw [m, mirror_mirror hs] at this; exact this
    rcases products (P := E8.Pt) he hf with p | p | p | p | p
    · rw [p]; exact flip h
    · have := flip (move he (step_neg hf) (by rw [dot_neg]; omega) h)
      rw [neg_neg] at this; exact this
    · exact absurd p d
    · exact move he hf p h
    · rw [p]; exact h
  intro M st e he x
  exact all e he x M st

/-- **The theorem.**  Every first-order motion of the endless E8 Flower is sphere-preserving. -/
theorem e8_rigid (M : Motion E8.Pt K) : SpherePreserving M :=
  rigid_of_odd e8_always_odd ⟨E8.b1, E8.b3, E8.b5, rfl, rfl, rfl, rfl, rfl, rfl⟩ M

end

end Rigid

#print axioms Rigid.e8_rigid
#print axioms Rigid.rigid_of_odd
#print axioms Rigid.all_occur
#print axioms Rigid.good_cut_bends
