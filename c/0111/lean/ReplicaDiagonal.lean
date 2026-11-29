import Mathlib.Algebra.Order.Chebyshev
import Mathlib.Analysis.Calculus.Deriv.MeanValue
import Mathlib.Analysis.Calculus.Deriv.Pow
import Mathlib.Analysis.SpecialFunctions.ExpDeriv
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic

namespace CircleGap

open Finset

noncomputable def phi (r : ℝ) : ℝ := r * Real.log r - r + 1

theorem phi_nonneg {r : ℝ} (hr : 0 ≤ r) : 0 ≤ phi r := by
  rcases eq_or_lt_of_le hr with h | h
  · simp [← h, phi]
  have cut := Real.log_le_sub_one_of_pos (inv_pos.mpr h)
  rw [Real.log_inv] at cut
  have mult := mul_le_mul_of_nonneg_left cut hr
  rw [mul_sub, mul_inv_cancel₀ h.ne', mul_one] at mult
  unfold phi
  linarith

theorem log_square_le_two_phi {r : ℝ} (hr : 1 ≤ r) :
    (Real.log r)^2 ≤ 2 * phi r := by
  have hlog := Real.log_nonneg hr
  let f : ℝ → ℝ := fun x => (x - 1) * Real.exp x + 1 - x ^ 2 / 2
  have hd (x : ℝ) : HasDerivAt f (x * (Real.exp x - 1)) x := by
    convert (((hasDerivAt_id x).sub_const 1).mul (Real.hasDerivAt_exp x)
      |>.add_const 1 |>.sub (((hasDerivAt_id x).pow 2).div_const 2)) using 1
    · funext y
      simp [f]
    · simp
      ring
  have hm : MonotoneOn f (Set.Ici 0) := by
    apply monotoneOn_of_deriv_nonneg (convex_Ici 0)
    · exact (continuous_iff_continuousAt.mpr (fun x => (hd x).continuousAt)).continuousOn
    · intro x _
      exact (hd x).differentiableAt.differentiableWithinAt
    · intro x hx
      have hx' : 0 ≤ x := interior_subset hx
      rw [(hd x).deriv]
      exact mul_nonneg hx' (sub_nonneg.mpr (Real.one_le_exp_iff.mpr hx'))
  have hn := hm (Set.mem_Ici.mpr le_rfl) (Set.mem_Ici.mpr hlog) hlog
  have hp : 0 < r := lt_of_lt_of_le zero_lt_one hr
  simp only [f, Real.exp_zero, Real.exp_log hp] at hn
  unfold phi
  linarith

section Mixture

variable {D B : Type*} [Fintype D] [Fintype B]

private theorem normalized_moment_ge_one (w u : D → ℝ) (hw : ∀ d, 0 ≤ w d)
    (tw : ∑ d, w d = 1) (tu : ∑ d, w d * u d = 1) :
    1 ≤ ∑ d, w d * (u d)^2 := by
  have hv : 0 ≤ ∑ d, w d * (u d - 1)^2 :=
    sum_nonneg (fun d _ => mul_nonneg (hw d) (sq_nonneg _))
  have he : (∑ d, w d * (u d - 1)^2) = (∑ d, w d * (u d)^2) - 1 := by
    calc
      _ = ∑ d, (w d * (u d)^2 - (w d * u d) * 2 + w d) := by
        apply sum_congr rfl
        intro d _
        ring
      _ = _ := by rw [sum_add_distrib, sum_sub_distrib, ← sum_mul, tw, tu]; ring
  rw [he] at hv
  linarith

private theorem normalized_log_le (w u : D → ℝ) (hw : ∀ d, 0 ≤ w d)
    (hu : ∀ d, 0 ≤ u d) (tu : ∑ d, w d * u d = 1)
    (v : ℝ) (hv : 0 < v) (hv_eq : (∑ d, w d * (u d)^2) = v) :
    (∑ d, w d * (u d * Real.log (u d))) ≤ Real.log v := by
  have step (d : D) :
      u d * Real.log (u d) ≤ u d * Real.log v + (u d)^2 / v - u d := by
    rcases eq_or_lt_of_le (hu d) with h | h
    · simp [← h]
    have cut := Real.log_le_sub_one_of_pos (div_pos h hv)
    rw [Real.log_div h.ne' hv.ne'] at cut
    have mult := mul_le_mul_of_nonneg_left cut h.le
    calc
      _ ≤ u d * (Real.log v + (u d / v - 1)) := by linarith
      _ = _ := by ring
  have result := sum_le_sum (fun d (_ : d ∈ (univ : Finset D)) =>
    mul_le_mul_of_nonneg_left (step d) (hw d))
  calc
    _ ≤ ∑ d, w d * (u d * Real.log v + (u d)^2 / v - u d) := result
    _ = ∑ d, ((w d * u d) * Real.log v + (w d * (u d)^2) / v - w d * u d) := by
      apply sum_congr rfl
      intro d _
      ring
    _ = _ := by
      rw [sum_sub_distrib, sum_add_distrib, ← sum_mul, ← sum_div, tu, hv_eq,
        div_self hv.ne']
      ring

/-- A likelihood-ratio form of the quadratic finite-alphabet copy bound.
For marginal mass p(b) and conditional mass q(d,b), take x(d,b) = q(d,b)/p(b)
on the positive marginal support. The right-hand sum is the ordinary
relative entropy of the two draws against the product of their marginals. -/
theorem replica_diagonal_lower_bound (w : D → ℝ) (p : B → ℝ) (x : D → B → ℝ)
    (hw : ∀ d, 0 ≤ w d) (hp : ∀ b, 0 ≤ p b) (hx : ∀ d b, 0 ≤ x d b)
    (tw : ∑ d, w d = 1) (tx : ∀ b, ∑ d, w d * x d b = 1) :
    let mix (a b : B) := ∑ d, w d * (x d a * x d b)
    (∑ b, p b * (∑ d, w d * (x d b * Real.log (x d b))))^2 ≤
      2 * Fintype.card B * ∑ a, ∑ b, (p a * p b) * phi (mix a b) := by
  classical
  let mix (a b : B) := ∑ d, w d * (x d a * x d b)
  let m (b : B) := ∑ d, w d * (x d b * Real.log (x d b))
  let l (b : B) := p b * Real.log (mix b b)
  have mix_nonneg (a b : B) : 0 ≤ mix a b :=
    sum_nonneg (fun d _ => mul_nonneg (hw d) (mul_nonneg (hx d a) (hx d b)))
  have diag (b : B) : (∑ d, w d * (x d b)^2) = mix b b := by simp [mix, pow_two]
  have mix_ge_one (b : B) : 1 ≤ mix b b :=
    (diag b) ▸ normalized_moment_ge_one w (fun d => x d b) hw tw (tx b)
  have m_le (b : B) : m b ≤ Real.log (mix b b) :=
    normalized_log_le w (fun d => x d b) hw (fun d => hx d b) (tx b)
      (mix b b) (zero_lt_one.trans_le (mix_ge_one b)) (diag b)
  have m_nonneg (b : B) : 0 ≤ m b := by
    have hsum := sum_nonneg (s := (univ : Finset D)) (f := fun d => w d * phi (x d b))
      (fun d _ => mul_nonneg (hw d) (phi_nonneg (hx d b)))
    simpa only [phi, mul_add, mul_sub, mul_one, sum_add_distrib, sum_sub_distrib,
      tx b, tw, sub_add_cancel, m] using hsum
  have left_nonneg : 0 ≤ ∑ b, p b * m b :=
    sum_nonneg (fun b _ => mul_nonneg (hp b) (m_nonneg b))
  have left_le : (∑ b, p b * m b) ≤ ∑ b, l b :=
    sum_le_sum (fun b _ => mul_le_mul_of_nonneg_left (m_le b) (hp b))
  have local_bound (a : B) : (l a)^2 ≤ 2 * (∑ b, (p a * p b) * phi (mix a b)) := by
    have hd := mul_le_mul_of_nonneg_left (log_square_le_two_phi (mix_ge_one a)) (sq_nonneg (p a))
    have hsingle := single_le_sum (s := (univ : Finset B))
      (f := fun b => (p a * p b) * phi (mix a b))
      (fun b _ => mul_nonneg (mul_nonneg (hp a) (hp b)) (phi_nonneg (mix_nonneg a b)))
      (mem_univ a)
    dsimp only [l]
    rw [mul_pow]
    rw [pow_two (p a)] at hd
    rw [pow_two (p a)]
    linarith
  change (∑ b, p b * m b)^2 ≤ 2 * Fintype.card B * _
  calc
    _ ≤ (∑ b, l b)^2 := pow_le_pow_left₀ left_nonneg left_le 2
    _ ≤ (Fintype.card B : ℝ) * ∑ b, (l b)^2 := by
      simpa using (sq_sum_le_card_mul_sum_sq (s := (univ : Finset B)) (f := l))
    _ ≤ _ := by
      have hs := sum_le_sum (fun a (_ : a ∈ (univ : Finset B)) => local_bound a)
      rw [← mul_sum] at hs
      have h := mul_le_mul_of_nonneg_left hs (Nat.cast_nonneg (Fintype.card B))
      simpa only [mul_assoc, mul_left_comm] using h

end Mixture

/-- The four-sample slack and the circle's stability certificate yield
an explicit improvement for alphabets of size at most M. -/
theorem alphabet_slack {M h g q : ℝ} (hM : 0 < M) (hh : 0 < h)
    (stability : 231 * q + 5 * g ≥ 14 * h)
    (slack : 3 * q^2 ≤ 4 * M * g) :
    min (7/5 * h) (3*h^2 / (4*33^2*M)) ≤ g := by
  by_cases hg : 7/5 * h ≤ g
  · exact min_le_of_left_le hg
  have hq : h / 33 ≤ q := by linarith
  have hs := pow_le_pow_left₀ (show 0 ≤ h / 33 by positivity) hq 2
  have hm : (3 * h^2) / (4*33^2*M) ≤ g := by
    apply (div_le_iff₀ (by positivity : 0 < 4*33^2*M)).2
    have hthree : 3 * (h / 33)^2 ≤ 4 * M * g := by linarith
    nlinarith [mul_le_mul_of_nonneg_left hthree (show 0 ≤ (33 : ℝ)^2 by positivity)]
  exact min_le_of_right_le hm

#print axioms replica_diagonal_lower_bound
#print axioms alphabet_slack

end CircleGap
