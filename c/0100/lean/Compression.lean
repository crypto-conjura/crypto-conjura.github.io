import Mathlib.Basic.Real.Basic
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Ring

/-!
Finite inequalities for the parity compression note. The Fourier characters
and the random-walk load estimate are identified in the written proof.
-/
noncomputable section
namespace Compression
open Finset

variable {I A S R : Type} [Fintype I] [Fintype A] [Fintype S] [Fintype R]

/-- Combine coordinates (label matrix, odd subset) with a common character. -/
theorem group_energy [DecidableEq A] (key : I → A) (w f : I → ℝ)
    (hw : ∀ i, 0 ≤ w i) (L : ℝ)
    (load : ∀ a, (∑ i, if key i = a then w i else 0) ≤ L) :
    (∑ a, (∑ i, if key i = a then w i * f i else 0)^2)
      ≤ L * ∑ i, w i * f i ^ 2 := by
  let v := fun (a : A) i => if key i = a then w i else 0
  have hv (a : A) (i : I) : 0 ≤ v a i := by
    unfold v
    split
    · exact hw _
    · exact le_rfl
  have aux (a : A) :
      (∑ i, if key i = a then w i * f i else 0)^2 ≤
        L * ∑ i, v a i * f i ^ 2 := by
    refine (sum_sq_le_sum_mul_sum_of_sq_le_mul univ
      (f := v a) (g := fun i => v a i * f i ^ 2)
      (fun i _ => hv a i) (fun i _ => mul_nonneg (hv a i) (sq_nonneg _)) ?_).trans
      (mul_le_mul_of_nonneg_right (load a) (sum_nonneg fun i _ =>
        mul_nonneg (hv a i) (sq_nonneg _)))
    intro i _
    unfold v
    split <;> exact le_of_eq (by ring)
  refine (sum_le_sum fun a _ => aux a).trans_eq ?_
  rw [← Finset.mul_sum, Finset.sum_comm]
  simp [v, ite_mul]

/-- Orthogonality of the characters in the sign table is sufficient. -/
theorem character_energy [DecidableEq A] (μ : S → ℝ) (χ : A → S → ℝ)
    (orth : ∀ a b, (∑ s, μ s * (χ a s * χ b s)) = if a = b then 1 else 0)
    (c : A → ℝ) :
    (∑ s, μ s * (∑ a, c a * χ a s)^2) = ∑ a, (c a)^2 := by
  simp only [sq, Finset.sum_mul_sum]
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  refine sum_congr rfl fun a _ => ?_
  rw [Finset.sum_comm]
  have h (b : A) :
      (∑ s, μ s * (c a * χ a s * (c b * χ b s))) =
        c a * c b * (if a = b then 1 else 0) := by
    rw [← orth, Finset.mul_sum]
    exact sum_congr rfl fun s _ => by ring
  simp [h]

/-- Convert the variance bound per message to a squared TV estimate.
p is the reference message law after unused symbols are removed.
d is half the difference of the two message probabilities. -/
theorem message_bound (μ : S → ℝ) (hμ : ∀ s, 0 ≤ μ s)
    (p : R → ℝ) (hp : ∀ r, 0 < p r) (total : ∑ r, p r = 1)
    (d : R → S → ℝ) (L : ℝ)
    (var : ∀ r, (∑ s, μ s * (d r s)^2) ≤ L * (p r * (1 - p r))) :
    (∑ s, μ s * (∑ r, |d r s|)^2) ≤ L * ((Fintype.card R : ℝ) - 1) := by
  have cs (s : S) : (∑ r, |d r s|)^2 ≤ ∑ r, (d r s)^2 / p r := by
    have h := sum_sq_le_sum_mul_sum_of_sq_le_mul univ
      (r := fun r => |d r s|) (f := p) (g := fun r => (d r s)^2 / p r)
      (fun i _ => (hp i).le) (fun i _ => div_nonneg (sq_nonneg _) (hp i).le)
      (fun i _ => by rw [sq_abs, mul_div_cancel₀ _ (hp i).ne'])
    rwa [total, one_mul] at h
  refine (sum_le_sum fun s _ => mul_le_mul_of_nonneg_left (cs s) (hμ s)).trans ?_
  simp only [Finset.mul_sum]
  rw [Finset.sum_comm]
  have aux (r : R) : (∑ s, μ s * ((d r s)^2 / p r)) ≤ L * (1 - p r) := by
    simp only [div_eq_mul_inv, ← mul_assoc, ← Finset.sum_mul]
    rw [← div_eq_mul_inv]
    exact (div_le_iff₀ (hp r)).mpr ((var r).trans_eq (by ring))
  refine (sum_le_sum fun r _ => aux r).trans_eq ?_
  rw [← Finset.mul_sum, Finset.sum_sub_distrib, total]
  simp

#print axioms group_energy
#print axioms character_energy
#print axioms message_bound
end Compression
