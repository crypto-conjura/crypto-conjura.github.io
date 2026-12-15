import Mathlib.Logic.Equiv.Fintype
import Mathlib.Data.Fintype.Perm
import Mathlib.Algebra.BigOperators.Group.Finset.Basic
import Mathlib.Algebra.BigOperators.Ring.Finset

/-!
Count the permutations compatible with an unmarked Simon table.
Each orbit is labelled by the image of its minimum representative
under a uniformly random permutation of the whole alphabet.
The variables x and y index distinct observed inputs and their labels.

For page 4 of c/0029 take X to be the ordered set of fixed-length bit
strings, A its nonzero strings and m a z = z XOR a. A full permutation
restricted to orbit representatives gives uniform distinct orbit labels:
each assignment has the same number of extensions on unused points.
Use the analyst’s full labels and the hit flags for the fixed-string
simulator, never the real decision bits.

Theorem adaptive_mass counts the compatible (period, permutation) pairs
in every set of candidate periods T for a feasible, unmarked history.
The factor count x y is positive and independent of T. Dividing by the
count for all periods gives the uniform distribution on surviving periods.
Theorem mixed_mass sums over a fixed finite set of compatible backgrounds.
Showing that the full simulator admits precisely this decomposition,
establishing the query bounds and passing to the infinite oracle are
outside this file.
-/
namespace Likelihood

open Equiv
open scoped Classical
noncomputable section

variable {X I A : Type} [LinearOrder X]

def rep (m : X → X) (z : X) := min z (m z)

theorem paired {m : X → X} (hm : Function.Involutive m) (z : X) :
    rep m (m z) = rep m z := by
  simp [rep, hm z, min_comm]

theorem separate {m : X → X} (hm : Function.Involutive m)
    {x : I → X} (hx : Function.Injective x)
    (clear : ∀ i j, m (x i) ≠ x j) :
    Function.Injective (fun i => rep m (x i)) := by
  intro i j h
  change min (x i) (m (x i)) = min (x j) (m (x j)) at h
  rcases le_total (x i) (m (x i)) with hi | hi <;>
    rcases le_total (x j) (m (x j)) with hj | hj
  · rw [min_eq_left hi, min_eq_left hj] at h
    exact hx h
  · rw [min_eq_left hi, min_eq_right hj] at h
    exact False.elim (clear j i h.symm)
  · rw [min_eq_right hi, min_eq_left hj] at h
    exact False.elim (clear i j h)
  · rw [min_eq_right hi, min_eq_right hj] at h
    exact hx (hm.injective h)

variable [Fintype X] [Finite I]

def count (u y : I → X) : ℕ :=
  Fintype.card {σ : Perm X // ∀ i, σ (u i) = y i}

/-- Precompose the whole permutation, including all unobserved points. -/
theorem same_count (u v y : I → X) (hu : Function.Injective u)
    (hv : Function.Injective v) : count u y = count v y := by
  obtain ⟨τ, hτ⟩ := Equiv.Perm.exists_extending_pair v u hv hu
  apply Fintype.card_congr
  exact {
    toFun := fun σ => ⟨τ.trans σ.val, fun i => by
      change σ.val (τ (v i)) = y i
      rw [hτ, σ.property]⟩
    invFun := fun σ => ⟨τ.symm.trans σ.val, fun i => by
      change σ.val (τ.symm (u i)) = y i
      rw [← hτ, τ.symm_apply_apply, σ.property]⟩
    left_inv := fun σ => by apply Subtype.ext; ext; simp
    right_inv := fun σ => by apply Subtype.ext; ext; simp }

theorem positive {x y : I → X} (hx : Function.Injective x)
    (hy : Function.Injective y) : 0 < count x y := by
  obtain ⟨σ, hσ⟩ := Equiv.Perm.exists_extending_pair x y hx hy
  exact Fintype.card_pos_iff.mpr ⟨⟨σ, hσ⟩⟩

variable (m : A → X → X) (allowed : A → Prop) (x y : I → X)

def survives (a : A) : Prop :=
  allowed a ∧ ∀ i j, m a (x i) ≠ x j

def weight (a : A) : ℕ :=
  if allowed a then count (fun i => rep (m a) (x i)) y else 0

theorem law (hm : ∀ a, Function.Involutive (m a)) (free : ∀ a z, m a z ≠ z)
    (hx : Function.Injective x) (hy : Function.Injective y) (a : A) :
    weight m allowed x y a = if survives m allowed x a then count x y else 0 := by
  by_cases h : allowed a
  · rw [weight, ite_eq_left h]
    by_cases good : ∀ i j, m a (x i) ≠ x j
    · rw [ite_eq_left (show survives m allowed x a from ⟨h, good⟩)]
      exact same_count _ _ _ (separate (hm a) hx good) hx
    · rw [ite_eq_right (show ¬survives m allowed x a from fun hs => good hs.2)]
      apply Fintype.card_eq_zero_iff.mpr
      refine ⟨fun σ => good ?_⟩
      intro i j hij
      have heq : y i = y j := by
        rw [← σ.property i, ← σ.property j]
        change σ.val (rep (m a) (x i)) = σ.val (rep (m a) (x j))
        rw [← hij, paired (hm a)]
      exact free a (x i) (by rw [hij, hy heq])
  · rw [weight, ite_eq_right h, ite_eq_right (show ¬survives m allowed x a from fun hs => h hs.1)]

theorem mass (hm : ∀ a, Function.Involutive (m a)) (free : ∀ a z, m a z ≠ z)
    (hx : Function.Injective x) (hy : Function.Injective y) (T : Finset A) :
    ∑ a ∈ T, weight m allowed x y a =
    (T.filter (survives m allowed x)).card * count x y := by
  simp_rw [law m allowed x y hm free hx hy]
  rw [← Finset.sum_filter, Finset.sum_const]
  simp

/-! Record the enriched analyst's view. Queries may depend on all past
entries. The list is newest first. The policy may ignore information. -/
inductive Query (A X : Type) where
  | label (z : X)
  | guess (a : A)

inductive Entry (A X : Type) where
  | seen (z w : X)
  | tried (a : A) (hit : Bool)

abbrev Policy (A X : Type) := List (Entry A X) → Query A X

def answer (a : A) (σ : Perm X) : Query A X → Entry A X
  | .label z => .seen z (σ (rep (m a) z))
  | .guess b => .tried b (decide (b = a))

def agrees (a : A) (σ : Perm X) : Entry A X → Prop
  | .seen z w => σ (rep (m a) z) = w
  | .tried b hit => decide (b = a) = hit

def play (P : Policy A X) (a : A) (σ : Perm X) : ℕ → List (Entry A X)
  | 0 => []
  | n+1 => let h := play P a σ n
           answer m a σ (P h) :: h

omit [Fintype X] in
theorem same_answer (a b : A) (σ τ : Perm X) (q : Query A X) :
    answer m a σ q = answer m b τ q ↔ agrees m a σ (answer m b τ q) := by
  cases q <;> simp [answer, agrees]

omit [Fintype X] in
theorem replay (P : Policy A X) (a b : A) (σ τ : Perm X) (n : ℕ) :
    play m P a σ n = play m P b τ n ↔
    ∀ e ∈ play m P b τ n, agrees m a σ e := by
  induction n with
  | zero => simp [play]
  | succ n ih =>
    simp only [play, List.cons.injEq, List.forall_mem_cons]
    constructor
    · rintro ⟨eq, tail⟩
      rw [tail] at eq
      exact ⟨(same_answer m a b σ τ _).mp eq, ih.mp tail⟩
    · rintro ⟨eq, tail⟩
      have h := ih.mpr tail
      refine ⟨?_, h⟩
      rw [h]
      exact (same_answer m a b σ τ _).mpr eq

def missed (h : List (Entry A X)) (a : A) := Entry.tried a false ∉ h

def fiber (P : Policy A X) (h : List (Entry A X)) (a : A) : ℕ :=
  Fintype.card {σ : Perm X // play m P a σ h.length = h}

omit [Fintype X] in
theorem length_play (P : Policy A X) (b : A) (τ : Perm X) (n : ℕ) :
    (play m P b τ n).length = n := by
  induction n with
  | zero => rfl
  | succ n ih => simp [play, ih]

omit [Fintype X] [Finite I] in
/-- Repeated queries and adaptive guesses impose no further restrictions
on a feasible history once distinct observations and misses are known. -/
theorem canonical (P : Policy A X) (h : List (Entry A X))
    (realized : ∃ b τ, play m P b τ h.length = h)
    (clean : ∀ b, Entry.tried b true ∉ h)
    (obs : ∀ z w, Entry.seen z w ∈ h ↔ ∃ i, x i = z ∧ y i = w)
    (a : A) (σ : Perm X) :
    play m P a σ h.length = h ↔
    missed h a ∧ ∀ i, σ (rep (m a) (x i)) = y i := by
  obtain ⟨b, τ, eq⟩ := realized
  have hrep := replay m P a b σ τ h.length
  rw [eq] at hrep
  rw [hrep]
  constructor
  · intro valid
    refine ⟨?_, fun i => valid _ ((obs _ _).mpr ⟨i, rfl, rfl⟩)⟩
    intro bad
    have hbad := valid _ bad
    simp [agrees] at hbad
  · rintro ⟨miss, hl⟩ e he
    cases e with
    | seen z w =>
      obtain ⟨i, rfl, rfl⟩ := (obs z w).mp he
      exact hl i
    | tried c hit =>
      cases hit with
      | true => exact False.elim (clean c he)
      | false =>
        have hc : c ≠ a := by rintro rfl; exact miss he
        simp [agrees, hc]

omit [Finite I] in
theorem adaptive_weight (P : Policy A X) (h : List (Entry A X))
    (realized : ∃ b τ, play m P b τ h.length = h)
    (clean : ∀ b, Entry.tried b true ∉ h)
    (obs : ∀ z w, Entry.seen z w ∈ h ↔ ∃ i, x i = z ∧ y i = w)
    (a : A) : fiber m P h a = weight m (missed h) x y a := by
  unfold fiber weight
  by_cases g : missed h a
  · rw [ite_eq_left g]
    apply Fintype.card_congr
    apply Equiv.subtypeEquivRight
    intro σ
    rw [canonical m x y P h realized clean obs a σ, and_iff_right g]
  · rw [ite_eq_right g]
    apply Fintype.card_eq_zero_iff.mpr
    exact ⟨fun σ => g ((canonical m x y P h realized clean obs a σ.val).mp σ.property).1⟩

theorem adaptive_mass (P : Policy A X) (h : List (Entry A X))
    (realized : ∃ b τ, play m P b τ h.length = h)
    (clean : ∀ b, Entry.tried b true ∉ h)
    (obs : ∀ z w, Entry.seen z w ∈ h ↔ ∃ i, x i = z ∧ y i = w)
    (hm : ∀ a, Function.Involutive (m a)) (free : ∀ a z, m a z ≠ z)
    (hx : Function.Injective x) (hy : Function.Injective y) (T : Finset A) :
    ∑ a ∈ T, fiber m P h a =
    (T.filter (survives m (missed h) x)).card * count x y := by
  simp_rw [adaptive_weight m x y P h realized clean obs]
  exact mass m (missed h) x y hm free hx hy T

/-- Sum over any finite collection of background completions that allow
the same local transcript. Backgrounds can give different adaptive policies.
Multiplicity can represent a shared finite denominator for their weights. -/
theorem mixed_mass {Ω : Type} (B : Finset Ω) (P : Ω → Policy A X)
    (h : List (Entry A X)) (realized : ∀ w ∈ B, ∃ b τ, play m (P w) b τ h.length = h)
    (clean : ∀ b, Entry.tried b true ∉ h)
    (obs : ∀ z w, Entry.seen z w ∈ h ↔ ∃ i, x i = z ∧ y i = w)
    (hm : ∀ a, Function.Involutive (m a)) (free : ∀ a z, m a z ≠ z)
    (hx : Function.Injective x) (hy : Function.Injective y) (T : Finset A) :
    (∑ w ∈ B, ∑ a ∈ T, fiber m (P w) h a) =
    B.card * ((T.filter (survives m (missed h) x)).card * count x y) := by
  calc
    _ = ∑ _w ∈ B, (T.filter (survives m (missed h) x)).card * count x y := by
      apply Finset.sum_congr rfl
      intro w hw
      exact adaptive_mass m x y (P w) h (realized w hw) clean obs hm free hx hy T
    _ = _ := by simp

#print axioms mixed_mass

#print axioms replay
#print axioms canonical
#print axioms adaptive_mass

#print axioms law
#print axioms positive
#print axioms mass
end
end Likelihood
