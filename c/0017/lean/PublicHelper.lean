import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp

/-!
Finite prediction tree for the public-helper note. At a leaf, u coordinates
still have at least two possible suffixes. The uniform independent posterior
and its reduction from the oracle model are justified on paper.
-/
noncomputable section
namespace PublicHelper

def phi (m : ℝ) := (m-1)*(m+2)/(2*m)

theorem drop (m : ℝ) (hm : 2 ≤ m) :
    phi m = 1 + (1-1/m)*phi (m-1) := by
  have h : 0 < m := by linarith
  have h' : 0 < m-1 := by linarith
  unfold phi
  field_simp
  ring

theorem increasing (m N : ℝ) (hm : 1 ≤ m) (h : m ≤ N) : phi m ≤ phi N := by
  have h1 : 0 < m := by linarith
  have h2 : 0 < N := by linarith
  unfold phi
  field_simp
  nlinarith [mul_nonneg (mul_pos h1 h2).le (sub_nonneg.mpr h)]

theorem half (N : ℝ) (hn : 2 ≤ N) : N/2 ≤ phi N := by
  have h : 0 < N := by linarith
  unfold phi
  field_simp
  nlinarith

theorem fresh (N : ℝ) (hn : 2 ≤ N) (u : ℕ) :
    (N+(u : ℝ))*(1-1/N)^u ≤ N := by
  have h : 0 < N := by linarith
  have h0 : 0 ≤ 1-1/N := by field_simp; linarith
  induction u with
  | zero => simp
  | succ u ih =>
    rw [pow_succ, Nat.cast_succ]
    have step : (N+((u : ℝ)+1))*(1-1/N) ≤ N+(u : ℝ) := by
      field_simp
      linarith
    have hx := mul_le_mul_of_nonneg_right step (pow_nonneg h0 u)
    linarith

/-- Cost and error of finite binary decisions. The first index is the
total potential. A hit resolves the chosen coordinate and a miss removes
one candidate. Free randomization mixes two strategies at the same state. -/
inductive Tree (r N : ℝ) : ℝ → ℝ → ℝ → Prop
  | stop (u : ℕ) (p e : ℝ) (hu : (u : ℝ) ≤ r) (hp : p ≤ (u : ℝ)*phi N)
      (he : 1-(1-1/N)^u ≤ e) : Tree r N p 0 e
  | query (m s a b e f : ℝ) (hm : 2 ≤ m)
      (hit : Tree r N s a e) (miss : Tree r N (s+phi (m-1)) b f) :
      Tree r N (s+phi m) (1+(1/m)*a+(1-1/m)*b) ((1/m)*e+(1-1/m)*f)
  | mix (p a b e f w : ℝ) (hw : 0 ≤ w) (hw' : w ≤ 1)
      (left : Tree r N p a e) (right : Tree r N p b f) :
      Tree r N p (w*a+(1-w)*b) (w*e+(1-w)*f)

theorem tree_bound {r N p q e : ℝ} (hn : 2 ≤ N) (tree : Tree r N p q e) :
    p ≤ q + phi N*(N+r)*e := by
  have ht : 0 ≤ phi N := by linarith [half N hn]
  induction tree with
  | stop u p e hu hp he =>
    have h : 0 ≤ N+(u : ℝ) := by linarith
    have h1 : (u : ℝ) ≤ (N+(u : ℝ))*e := by
      linarith [fresh N hn u, mul_le_mul_of_nonneg_left he h]
    have he' : 0 ≤ e := by
      by_contra! hb
      have h2 := mul_neg_of_pos_of_neg (show 0 < N+(u : ℝ) by linarith) hb
      linarith
    have h2 := h1.trans (mul_le_mul_of_nonneg_right (add_le_add_right hu N) he')
    linarith [mul_le_mul_of_nonneg_left h2 ht]
  | query m s a b e f hm _ _ ih ik =>
    have h : 0 < m := by linarith
    have hw : 0 ≤ 1-1/m := by field_simp; linarith
    rw [drop m hm]
    linarith only [mul_le_mul_of_nonneg_left ih (show 0 ≤ 1/m by positivity),
      mul_le_mul_of_nonneg_left ik hw]
  | mix p a b e f w hw hw' _ _ ih ik =>
    linarith only [mul_le_mul_of_nonneg_left ih hw,
      mul_le_mul_of_nonneg_left ik (sub_nonneg.mpr hw')]

theorem adaptive {r N q e : ℝ} (hn : 2 ≤ N) (hq : 0 ≤ q)
    (tree : Tree r N (r*phi N) q e) : r-2*q/N ≤ (N+r)*e := by
  have h := tree_bound hn tree
  have hn' : 0 < N := by linarith
  have hp : 0 < phi N := by linarith [half N hn]
  have aux : q ≤ phi N * (2*q/N) := by
    field_simp
    nlinarith [mul_le_mul_of_nonneg_right (half N hn) hq]
  apply le_of_mul_le_mul_left _ hp
  linarith

theorem chosen_scale {r N q b e : ℝ} (hb : 0 ≤ b) (hbq : b ≤ q) (hr : 0 < r) (hn : 2 ≤ N)
    (hq : r^2 ≤ q) (hl : 4*q ≤ r*N) (hu : r*N ≤ 8*q)
    (tree : Tree r N (r*phi N) b e) : r^2 ≤ 18*q*e := by
  have h := adaptive hn hb tree
  have hn' : 0 < N := by linarith
  have h1 : r/2 ≤ (N+r)*e := by
    have hh : 2*b/N ≤ r/2 := by field_simp; linarith
    linarith
  have he : 0 ≤ e := by
    by_contra! hb
    linarith [mul_neg_of_pos_of_neg (show 0 < N+r by linarith) hb]
  have h2 : r*(N+r) ≤ 9*q := by nlinarith
  linarith only [mul_le_mul_of_nonneg_left h1 hr.le, mul_le_mul_of_nonneg_right h2 he]
end PublicHelper

#print axioms PublicHelper.drop
#print axioms PublicHelper.increasing
#print axioms PublicHelper.half
#print axioms PublicHelper.fresh
#print axioms PublicHelper.tree_bound
#print axioms PublicHelper.adaptive
#print axioms PublicHelper.chosen_scale
