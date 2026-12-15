import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Data.Finset.Powerset
import Mathlib.Basic.Complex.Basic

/-!
The finite masking identity for the noise comparison. The input b is the
baseline noise weight with the smaller representative on every active
block. The hypotheses express one unit of weight per complement and
membership of the difference in the code. No concentration or asymptotic
bounds are claimed by this file.
-/
noncomputable section
open Finset
namespace Mask
variable {G T : Type} [AddCommGroup G] (C : AddSubgroup G) [Fintype C]

def visible (f : G → ℝ) (z : G) := ∑ u : C, f ((u : G) + z)

theorem hide (f : G → ℝ) (x z : G) (h : x - z ∈ C) :
    visible C f x = visible C f z := by
  let v : C := ⟨x-z,h⟩
  unfold visible
  apply Fintype.sum_equiv (Equiv.addRight v)
  intro u
  change f ((u:G) + x) = f (((u:G) + (x-z)) + z)
  rw [add_assoc, sub_add_cancel]

/-- With an arbitrary visible payoff, the mass on each layer of choices
still has the binomial dependence on r. -/
theorem layer (f : G → ℝ) (z : G) (noise : Finset T → G)
    (wt : G → ℕ) (s : Finset T) (b m r : ℕ) (p : ℝ)
    (bound : b + s.card ≤ m)
    (coset : ∀ t ∈ s.powerset, noise t - z ∈ C)
    (weight : ∀ t ∈ s.powerset, wt (noise t) = b + t.card) :
    ∑ t ∈ s.powersetCard r, p ^ wt (noise t) *
      (1-p) ^ (m - wt (noise t)) * visible C f (noise t) =
    (p^b * (1-p)^(m-b-s.card) * visible C f z) *
      (s.card.choose r * p^r * (1-p)^(s.card-r)) := by
  classical
  have hi (t : Finset T) (ht : t ∈ s.powersetCard r) :
      p ^ wt (noise t) * (1-p) ^ (m - wt (noise t)) * visible C f (noise t) =
      (p^b * (1-p)^(m-b-s.card) * visible C f z) *
        (p^r * (1-p)^(s.card-r)) := by
    obtain ⟨sub, eq⟩ := mem_powersetCard.mp ht
    have h := mem_powerset.mpr sub
    have hr := card_le_card sub
    rw [weight t h, hide C f _ z (coset t h), eq, pow_add,
        show m - (b+r) = m-b-s.card+(s.card-r) by omega, pow_add]
    ring
  rw [sum_congr rfl hi, sum_const, card_powersetCard, nsmul_eq_mul]
  ring

/-- Conditional generating function after the visible data have been fixed. -/
theorem generating (j b : ℕ) (p z : ℂ) :
    (∑ r ∈ range (j+1), (j.choose r : ℂ) * p^r * (1-p)^(j-r) * z^(b+r)) =
      z^b * (1-p+p*z)^j := by
  rw [add_comm (1-p), add_pow, mul_sum]
  refine sum_congr rfl ?_
  intro r _
  rw [pow_add, mul_pow]
  ring

/-- Three independent tests with acceptance probabilities x, y and t.
The expected acceptance of the extra coin is affine in the challenge t. -/
def coin (x y t : ℝ) : ℝ :=
  t * (x*(1-y) + (x*y+(1-x)*(1-y))/2) + (1-t)/2

theorem bias (x y : ℝ) :
    coin x y x - coin x y y = (x-y)^2 / 2 := by
  unfold coin
  ring

#print axioms generating
#print axioms bias
#print axioms hide
#print axioms layer
end Mask
