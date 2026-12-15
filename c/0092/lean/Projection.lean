import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.Linarith

/-!
Finite ingredients in the four-message projection test.
We sum unnormalised masses. Take the index i to include the first message
and any coins. 'hit i' is the nonnegative mass of hidden successes at i.
'density i' is the mass of i times the fraction of completable replies.
The negligible-error and computational assumptions are outside this file.
-/
namespace HiddenProjection
open Finset
open scoped BigOperators

section Density
variable {I : Type} [Fintype I] (ρ : ℚ) (hit density : I → ℚ)
variable (mass : I → ℚ) (exceptional : I → Prop) [DecidablePred exceptional]

-- The total cost of exceptional rows plus the average membership test.
theorem transfer (hρ : 0 ≤ ρ) (hd : ∀ i, 0 ≤ density i)
    (hm : ∀ i, hit i ≤ mass i)
    (cover : ∀ i, ¬ exceptional i → 0 < hit i → ρ * mass i ≤ density i) :
    ρ * ∑ i, hit i ≤
      ρ * (∑ i, if exceptional i then mass i else 0) + ∑ i, density i := by
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun i _ => ?_
  by_cases h : exceptional i
  · simp only [h, ↓reduceIte]
    exact le_add_of_le_of_nonneg (mul_le_mul_of_nonneg_left (hm i) hρ) (hd i)
  simp only [h, ↓reduceIte, mul_zero, zero_add]
  by_cases hp : 0 < hit i
  · exact (mul_le_mul_of_nonneg_left (hm i) hρ).trans (cover i h hp)
  exact (mul_nonpos_of_nonneg_of_nonpos hρ (le_of_not_gt hp)).trans (hd i)

-- Without a density condition, all remaining success must land on thin rows.
theorem sparse (hρ : 0 ≤ ρ) (hd : ∀ i, 0 ≤ density i)
    (hm : ∀ i, hit i ≤ mass i) (nonempty : ∀ i, 0 < hit i → 0 < density i) :
    ρ * ∑ i, hit i ≤
      ρ * (∑ i, if 0 < density i ∧ density i < ρ * mass i then hit i else 0) +
      ∑ i, density i := by
  rw [Finset.mul_sum, Finset.mul_sum, ← Finset.sum_add_distrib]
  refine Finset.sum_le_sum fun i _ => ?_
  split
  · exact le_add_of_nonneg_right (hd i)
  next h =>
    rw [mul_zero, zero_add]
    by_cases hp : 0 < hit i
    · have hbig := le_of_not_gt (fun he => h ⟨nonempty i hp, he⟩)
      exact (mul_le_mul_of_nonneg_left (hm i) hρ).trans hbig
    exact (mul_nonpos_of_nonneg_of_nonpos hρ (le_of_not_gt hp)).trans (hd i)

theorem probability_bound {p q δ ε η r : ℚ} (hr : 0 < r)
    (test : p ≤ q + δ) (density_bound : r * q ≤ r * η + ε) :
    p ≤ δ + η + ε / r := by
  have h : q - η ≤ ε / r := (le_div_iff₀ hr).mpr (by linarith)
  linarith
end Density

-- X indexes assignments outside a chosen monomial, Y assignments inside.
-- The polynomial argument that each row has odd parity is on page 3.
theorem weight_of_fibers {X Y : Type} [Fintype X] [Fintype Y]
    (v : X → Y → ℕ) (meets : ∀ x, ∃ y, v x y = 1) :
    Fintype.card X ≤ ∑ x, ∑ y, v x y := by
  classical
  calc
    Fintype.card X = ∑ _ : X, (1 : ℕ) := by simp
    _ ≤ ∑ x, ∑ y, v x y := by
      refine Finset.sum_le_sum fun x _ => ?_
      obtain ⟨y, hy⟩ := meets x
      simpa only [hy] using
        (Finset.single_le_sum (f := v x) (fun i _ => Nat.zero_le _) (Finset.mem_univ y))

-- Guessing one independent slot in a public table.
theorem random_slot {X J : Type} [Fintype X] [Fintype J] [DecidableEq J]
    (selected : X → J) (score : X → ℕ) :
    (∑ j, ∑ x, if selected x = j then score x else 0) = ∑ x, score x := by
  rw [Finset.sum_comm]
  simp

#print axioms transfer
#print axioms sparse
#print axioms probability_bound
#print axioms weight_of_fibers
#print axioms random_slot
end HiddenProjection
