import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.FieldSimp
import Mathlib.Tactic.Ring

/-!
Finite inequalities for the SBP fiber note. The Gaussian expansions,
their analytic error bounds and the probability arguments are on paper.
-/
noncomputable section
namespace Overlap

def poly (t : ℝ) := 38/100*t + 21/100*t^2 + 13/100*t^3 +
    8/100*t^4 + 20/100*t^5

def lower (t : ℝ) := t/2 + 5/24*t^2 + 23/240*t^3 +
    2057/40320*t^4 + 2477/80640*t^5

theorem envelope (t a b c d : ℝ) (h : 0 ≤ t) (ht : t ≤ 1)
    (ha : a ≤ 38/100) (hb : b ≤ 21/100)
    (hc : c ≤ 13/100) (hd : d ≤ 8/100) :
    a*t + b*t^2 + c*t^3 + d*t^4 + (1-a-b-c-d)*t^5 ≤ poly t := by
  have h1 := mul_nonneg (sub_nonneg.mpr ht) h
  have h2 := mul_nonneg h1 h
  have h3 := mul_nonneg h2 h
  have h4 := mul_nonneg h3 h
  have u : 0 ≤ t - t^5 := by linarith
  have v : 0 ≤ t^2 - t^5 := by linarith
  have w : 0 ≤ t^3 - t^5 := by linarith
  have x : 0 ≤ t^4 - t^5 := by linarith
  unfold poly
  linarith [mul_le_mul_of_nonneg_right ha u, mul_le_mul_of_nonneg_right hb v,
    mul_le_mul_of_nonneg_right hc w, mul_le_mul_of_nonneg_right hd x]

theorem margin (t : ℝ) (h : 0 ≤ t) (ht : t ≤ 81/100) :
    poly t + 3/500*t ≤ lower t := by
  have a : t^2 ≤ 81/100*t := by nlinarith
  have b : t^3 ≤ (81/100)^2*t := by linarith [mul_le_mul_of_nonneg_right a h]
  have c : t^4 ≤ (81/100)^3*t := by linarith [mul_le_mul_of_nonneg_right b h]
  have d : t^5 ≤ (81/100)^4*t := by linarith [mul_le_mul_of_nonneg_right c h]
  unfold poly lower
  linarith

theorem type_factor (p s : ℝ) (hp : 49/100 ≤ p) (hp' : p ≤ 51/100)
    (hs : |s-p| ≤ 1/1000) :
    s*((1-p)/p) + (1-s)*(p/(1-p)) ≤ 1 + 1/10000 := by
  have h : 0 < p := by linarith
  have hh : 0 < 1-p := by linarith
  have hx : |1-2*p| ≤ 1/50 := abs_le.mpr (by constructor <;> linarith)
  have hb := mul_le_mul hs hx (abs_nonneg _) (by norm_num)
  rw [← abs_mul] at hb
  have hl := (abs_le.mp hb).2
  have hd : 2499/10000 ≤ p*(1-p) := by nlinarith
  field_simp
  linarith

theorem bulk (t i l b r : ℝ) (ht : 0 ≤ t) (hl : l ≤ t)
    (hgap : l + 3/1000*t ≤ i) (hb : b ≤ l + t/10000)
    (hb0 : 0 ≤ b) (hr : r ≤ 1001/1000) :
    r*b ≤ i - t/1000 := by
  linarith [mul_le_mul_of_nonneg_right hr hb0]

theorem edge (u entropy loss r : ℝ) (hu : 0 ≤ u)
    (hh : entropy ≤ 64/100*u) (hl : 49/100*(4/3)*u ≤ loss)
    (hr : 99/100 ≤ r) : entropy - r*loss ≤ -u/200 := by
  have h : 0 ≤ loss := by linarith
  linarith [mul_le_mul_of_nonneg_right hr h]

theorem shell_identity (a b p s rho : ℝ)
    (ha : a = p + (1-p)*rho) (hb : b = 1-p+p*rho)
    (hp : 0 < p) (hp' : p < 1) :
    s*(a/p) + (1-s)*(b/(1-p)) =
      1+(s*((1-p)/p)+(1-s)*(p/(1-p)))*rho := by
  have h : 0 < 1-p := by linarith
  rw [ha, hb]
  field_simp
  ring

#print axioms envelope
#print axioms margin
#print axioms type_factor
#print axioms bulk
#print axioms edge
#print axioms shell_identity

end Overlap
