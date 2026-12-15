import Mathlib.Topology.Instances.Real.Lemmas
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Tactic.Ring

/-!
Finite ingredients in the fixed-budget converse. The families in
common_price index the policy and the subset of successful paths.
Their closedness and the tilted-law estimates are shown on paper.
-/
noncomputable section
namespace Crossing
open Finset

theorem common_price {I J : Type} [Finite I] [Finite J]
    (lo : I → Set ℝ) (hi : J → Set ℝ)
    (cl : ∀ i, IsClosed (lo i)) (ch : ∀ j, IsClosed (hi j))
    {a b : ℝ} (hab : a ≤ b)
    (start : ∃ j, a ∈ hi j) (finish : ∃ i, b ∈ lo i)
    (cover : ∀ x ∈ Set.Icc a b, (∃ i, x ∈ lo i) ∨ ∃ j, x ∈ hi j) :
    ∃ x ∈ Set.Icc a b, ∃ i j, x ∈ lo i ∧ x ∈ hi j := by
  have sub : Set.Icc a b ⊆ (⋃ i, lo i) ∪ (⋃ j, hi j) := by
    intro x hx
    simpa only [Set.mem_union, Set.mem_iUnion] using cover x hx
  obtain ⟨x, hx, hl, hh⟩ := isPreconnected_closed_iff.mp isPreconnected_Icc
    _ _ (isClosed_iUnion_of_finite cl) (isClosed_iUnion_of_finite ch) sub
    ⟨b, Set.right_mem_Icc.mpr hab, Set.mem_iUnion.mpr finish⟩
    ⟨a, Set.left_mem_Icc.mpr hab, Set.mem_iUnion.mpr start⟩
  obtain ⟨i, hi'⟩ := Set.mem_iUnion.mp hl
  obtain ⟨j, hj⟩ := Set.mem_iUnion.mp hh
  exact ⟨x, hx, i, j, hi', hj⟩

/-- Walk from x(0) to x(t). No monotonicity or bound on jumps is needed. -/
theorem crosses {t : ℕ} (ht : 0 < t) (x : ℕ → ℝ) (m : ℝ)
    (lo : x 0 ≤ m) (hi : m ≤ x t) :
    ∃ k < t, x k ≤ m ∧ m ≤ x (k+1) := by
  induction t with
  | zero => exact False.elim ((Nat.lt_irrefl _) ht)
  | succ t ih =>
    by_cases h : x t ≤ m
    · exact ⟨t, Nat.lt_succ_self _, h, hi⟩
    cases t with
    | zero => exact False.elim (h lo)
    | succ n =>
      obtain ⟨k, hk, l, r⟩ := ih (Nat.succ_pos _) (le_of_not_ge h)
      exact ⟨k, Nat.lt_succ_of_lt hk, l, r⟩

/-- The sum of the crossing probabilities pays for the endpoint event. -/
theorem crossing_mass {Ω : Type} [Fintype Ω] (p : Ω → ℝ) (hp : ∀ a, 0 ≤ p a)
    {t : ℕ} (ht : 0 < t) (x : Ω → ℕ → ℝ) (m : ℝ) :
    (∑ a, if x a 0 ≤ m ∧ m ≤ x a t then p a else 0) ≤
      ∑ k ∈ range t, ∑ a, if x a k ≤ m ∧ m ≤ x a (k+1) then p a else 0 := by
  rw [Finset.sum_comm]
  refine sum_le_sum fun a _ => ?_
  have hn (k : ℕ) : 0 ≤ (if x a k ≤ m ∧ m ≤ x a (k+1) then p a else 0) := by
    split
    · exact hp a
    · exact le_rfl
  split
  next h =>
    obtain ⟨k, hk, u, v⟩ := crosses ht (x a) m h.1 h.2
    have one := single_le_sum (f := fun i =>
      if x a i ≤ m ∧ m ≤ x a (i+1) then p a else 0)
      (fun i _ => hn i) (mem_range.mpr hk)
    simpa only [ite_eq_left (And.intro u v)] using one
  next => exact sum_nonneg fun k _ => hn k

/-- Conditional crossing estimate in exponential units. Here x is the
current weight, y is the fresh multiplier, w its tilted law and
A the threshold. The removed multiplier is at least one. -/
theorem crossing_charge {I : Type} [Fintype I] (w y : I → ℝ)
    (hw : ∀ i, 0 ≤ w i) (hy : ∀ i, 0 ≤ y i) {D x A : ℝ} (hD : 0 ≤ D)
    (hx : 0 ≤ x) (h : D * (∑ i, w i * y i) ≤ 1) :
    D * (A * ∑ i, if A ≤ x * y i then w i else 0) ≤ x := by
  have aux : A * (∑ i, if A ≤ x * y i then w i else 0)
      ≤ x * ∑ i, w i * y i := by
    rw [Finset.mul_sum, Finset.mul_sum]
    refine sum_le_sum fun i _ => ?_
    split
    next he =>
      exact (mul_le_mul_of_nonneg_right he (hw i)).trans_eq (by ring)
    next =>
      rw [mul_zero]
      exact mul_nonneg hx (mul_nonneg (hw i) (hy i))
  refine (mul_le_mul_of_nonneg_left aux hD).trans ?_
  rw [mul_left_comm D]
  exact mul_le_of_le_one_right hx h

#print axioms common_price
#print axioms crosses
#print axioms crossing_mass
#print axioms crossing_charge
end Crossing
