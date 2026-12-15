import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-!
Scalar steps for c/0012. The matrix estimates, norm conversion and the
identification of the eighth powers of the eigenvalues are external.
-/
namespace Unequal
open Finset

/-- x i is the eighth power of an absolute eigenvalue. -/
theorem spectral_gap {I : Type} [Fintype I] [DecidableEq I]
    (x : I → ℝ) (hx : ∀ i, 0 ≤ x i) (k : I) (hk : ∀ i, x i ≤ x k)
    (u v a b : ℝ) (hu : u = ∑ i, x i) (hv : v = ∑ i, (x i)^2)
    (hu0 : 0 < u) (hv0 : 0 < v)
    (ha : u*a < v) (hb : u * (u^2-v) < 2*v*b) :
    a < x k ∧ ∀ j, j ≠ k → x j < b := by
  have hvx : v ≤ u * x k := by
    rw [hu, hv, sum_mul]
    exact sum_le_sum fun i _ => by rw [sq]; exact mul_le_mul_of_nonneg_left (hk i) (hx i)
  refine ⟨lt_of_mul_lt_mul_left (ha.trans_le hvx) hu0.le, ?_⟩
  intro j hj
  let S := (univ : Finset I).erase k
  have hs : ∑ i ∈ S, x i = u - x k := by
    rw [eq_sub_iff_add_eq, hu]
    exact sum_erase_add _ _ (mem_univ k)
  have hjx : x j ≤ u - x k := by
    rw [← hs]
    exact single_le_sum (f := x) (fun i _ => hx i) (mem_erase.mpr ⟨hj, mem_univ j⟩)
  have hs2 : v - (x k)^2 ≤ (u - x k)^2 := by
    have hh : ∑ i ∈ S, (x i)^2 = v - (x k)^2 := by
      rw [eq_sub_iff_add_eq, hv]
      exact sum_erase_add _ _ (mem_univ k)
    rw [← hh, ← hs, sq (∑ i ∈ S, x i), sum_mul]
    exact sum_le_sum fun i hi => by
      rw [sq]
      exact mul_le_mul_of_nonneg_left
        (single_le_sum (f := x) (fun l _ => hx l) hi) (hx i)
  have hgap : 2 * x k * x j ≤ u^2 - v := by
    nlinarith [mul_le_mul_of_nonneg_left hjx (hx k)]
  by_contra! h
  have hbase := mul_le_mul_of_nonneg_left h (show 0 ≤ 2*v by positivity)
  have htop := mul_le_mul_of_nonneg_right hvx (show 0 ≤ 2*x j by have := hx j; positivity)
  have hbot := mul_le_mul_of_nonneg_left hgap hu0.le
  linarith

/-- Norms along a dominant line, its support complement and the remaining space.
The step inequalities are scaled by 2^50. -/
structure Inside (x y z : ℝ) : Prop where
  x0 : 0 ≤ x
  y0 : 0 ≤ y
  z0 : 0 ≤ z
  yx : y ≤ x
  zx : 2*z ≤ x

structure Step (B g x y z X Y Z : ℝ) : Prop where
  yy : 0 ≤ Y
  zz : 0 ≤ Z
  lower : B*x - g*z ≤ X
  middle : Y ≤ (11/10)*y + g*z
  upper : 100*Z^2 ≤ 9*(x^2+y^2+z^2)

theorem step {B g x y z X Y Z : ℝ} (hB : 8/5 ≤ B) (hg : 0 ≤ g) (hl : g ≤ 3/10)
    (h : Inside x y z) (f : Step B g x y z X Y Z) :
    Inside X Y Z ∧ (B-g/2)*x ≤ X := by
  obtain ⟨hx, hy, hz, hyx, hzx⟩ := h
  have he : g*z ≤ 3/20*x := by nlinarith [mul_le_mul_of_nonneg_right hl hz]
  have hX : 29/20*x ≤ X := by nlinarith [f.lower, mul_le_mul_of_nonneg_right hB hx]
  have hY : Y ≤ 5/4*x := by linarith [f.middle]
  have hZ : 2*Z ≤ x := by
    by_contra! hn
    nlinarith [f.upper, sq_le_sq' (show -x ≤ y by linarith) hyx,
      sq_le_sq' (show -x ≤ 2*z by linarith) hzx,
      mul_pos (sub_pos.mpr hn) (show 0 < 2*Z+x by linarith)]
  refine ⟨⟨by linarith, f.yy, f.zz, by linarith, by linarith⟩, ?_⟩
  nlinarith [f.lower, mul_le_mul_of_nonneg_left hzx hg]

theorem product (B g : ℝ) (x y z : ℕ → ℝ) (hB : 8/5 ≤ B)
    (hg : 0 ≤ g) (hl : g ≤ 3/10) (h0 : Inside (x 0) (y 0) (z 0))
    (start : x 0 = 1) (m : ℕ)
    (steps : ∀ i < m, Step B g (x i) (y i) (z i) (x (i+1)) (y (i+1)) (z (i+1))) :
    Inside (x m) (y m) (z m) ∧ (B-g/2)^m ≤ x m := by
  induction m with
  | zero => exact ⟨h0, by rw [start, pow_zero]⟩
  | succ m ih =>
    obtain ⟨hm, hb⟩ := ih fun i hi => steps i (Nat.lt_succ_of_lt hi)
    obtain ⟨hs, hs'⟩ := step hB hg hl hm (steps m (Nat.lt_succ_self _))
    rw [pow_succ']
    exact ⟨hs, (mul_le_mul_of_nonneg_left hb (by linarith)).trans hs'⟩

theorem threshold (r m : ℕ) (hr : 24 ≤ r) (hm : 4*m ≤ r+2) :
    80 + 50*m < 36*(r/2-1) := by omega

/-- Combine the conditional product and the two TV conversions. -/
theorem compare (r m : ℕ) (hr : 24 ≤ r) (hm : 4*m ≤ r+2)
    (B g : ℝ) (x y z : ℕ → ℝ) (hB : 8/5 ≤ B)
    (hg : 0 ≤ g) (hl : g ≤ 3/10) (h0 : Inside (x 0) (y 0) (z 0))
    (start : x 0 = 1)
    (steps : ∀ i < m, Step B g (x i) (y i) (z i) (x (i+1)) (y (i+1)) (z (i+1)))
    (full sparse : ℝ) (hf : full * 2^(36*(r/2-1)) ≤ 2^15)
    (hs : x m ≤ sparse * 2^(65+50*m)) : full < sparse := by
  have hp := (product B g x y z hB hg hl h0 start m steps).2
  have h1 : 1 ≤ sparse * 2^(65+50*m) :=
    (one_le_pow₀ (show 1 ≤ B-g/2 by linarith)).trans (hp.trans hs)
  have ht : (2:ℝ)^15 * 2^(65+50*m) < 2^(36*(r/2-1)) := by
    rw [← pow_add]
    apply pow_lt_pow_right₀ (by norm_num : (1:ℝ) < 2)
    have := threshold r m hr hm
    omega
  have hlower := mul_le_mul_of_nonneg_right h1 (show 0 ≤ (2:ℝ)^(36*(r/2-1)) by positivity)
  have hupper := mul_le_mul_of_nonneg_right hf (show 0 ≤ (2:ℝ)^(65+50*m) by positivity)
  apply lt_of_mul_lt_mul_right _ (show 0 ≤ (2:ℝ)^(36*(r/2-1)) * 2^(65+50*m) by positivity)
  linarith

#print axioms compare
#print axioms spectral_gap
#print axioms step
#print axioms product
#print axioms threshold
end Unequal
