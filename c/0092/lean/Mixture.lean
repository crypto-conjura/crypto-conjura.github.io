import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.Linarith

/-!
Finite argument for the Appendix A comparison in c/0092.
The fixed ceiling for every mixed strategy is a hypothesis.
This file does not assert it for any concrete PCP or formalize efficiency.
-/
namespace FixedCeiling
open Finset
open scoped BigOperators

def mix (a b c : ℚ) := (1-a)*b + a*c

-- b is a common baseline test probability on the two overlapping marginals.
theorem gap {a b c d : ℚ} (ha : 0 ≤ a)
    (hc : 0 ≤ c ∧ c ≤ 1) (hd : 0 ≤ d ∧ d ≤ 1) :
    |mix a b c - mix a b d| ≤ a := by
  unfold mix
  exact abs_le.mpr ⟨by nlinarith [mul_nonneg ha hc.1, mul_le_mul_of_nonneg_left hd.2 ha],
                    by nlinarith [mul_nonneg ha hd.1, mul_le_mul_of_nonneg_left hc.2 ha]⟩

variable {Q A : Type} [Fintype Q]

-- A response includes the choice of instance. Bad means false and accepted.
theorem existence_bound (w : Q → ℚ) (hw : ∀ q, 0 ≤ w q)
    (bad : Q → A → Prop) [dr : ∀ q, DecidablePred (bad q)]
    [dec : DecidablePred (fun q => ∃ x, bad q x)] (base : Q → A)
    {a s : ℚ} (ha : 0 < a) (hu : a ≤ 1)
    (ceiling : ∀ strat : Q → A, (∑ q, w q *
      mix a (if bad q (base q) then 1 else 0) (if bad q (strat q) then 1 else 0)) ≤ s) :
    (∑ q, w q * (if ∃ x, bad q x then 1 else 0)) ≤ s / a := by
  let best (q : Q) : A := if h : ∃ x, bad q x then Classical.choose h else base q
  rw [le_div_iff₀ ha, Finset.sum_mul]
  refine le_trans (Finset.sum_le_sum ?_) (ceiling best)
  intro q _
  rw [mul_assoc]
  apply mul_le_mul_of_nonneg_left _ (hw q)
  by_cases h : ∃ x, bad q x
  · have hb : bad q (best q) := by
      simp only [best, h, ↓reduceDIte]
      exact Classical.choose_spec h
    by_cases he : bad q (base q) <;> simp [mix, h, hb, he]
    linarith
  · have hn : ∀ x, ¬ bad q x := not_exists.mp h
    simp [mix, hn]

-- A fixed list with no bad response, if total bad mass is below one.
theorem good_list (w : Q → ℚ) (hw : ∀ q, 0 ≤ w q) (norm : ∑ q, w q = 1)
    (bad : Q → Prop) [DecidablePred bad]
    (small : (∑ q, w q * (if bad q then 1 else 0)) < 1) :
    ∃ q, 0 < w q ∧ ¬ bad q := by
  by_contra h
  have e : (∑ q, w q * (if bad q then 1 else 0)) = ∑ q, w q := by
    refine Finset.sum_congr rfl (fun q _ => ?_)
    by_cases hq : bad q
    · simp [hq]
    have wz : w q = 0 :=
      le_antisymm (le_of_not_gt (fun hp => h ⟨q, hp, hq⟩)) (hw q)
    simp [wz]
  exact (ne_of_lt small) (e.trans norm)

-- Equality tests comparing all lists to a single reference marginal.
theorem header (succ ref : Q → ℚ) (err : ℚ) (norm : ∑ u, ref u = 1)
    (comparison : ∀ u, succ u ≤ ref u + err) :
    (∑ u, succ u) ≤ 1 + (Fintype.card Q : ℚ) * err := by
  have h := Finset.sum_le_sum (s := univ) (fun u _ => comparison u)
  simpa [Finset.sum_add_distrib, norm] using h

#print axioms gap
#print axioms existence_bound
#print axioms good_list
#print axioms header
end FixedCeiling
