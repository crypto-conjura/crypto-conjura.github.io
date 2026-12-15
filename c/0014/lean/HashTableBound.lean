import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Tactic.Linarith

/-!
Finite counting for the fresh oracle table on page 3.
A table is indexed by I. True denotes a zero hash bit.
We count before dividing by the number of tables or the size of I.
No computational assumption or signature scheme is formalized here.
-/
namespace FreshTable
open Finset
open scoped BigOperators

variable {I : Type} [Fintype I] [DecidableEq I]

def sign (t : I → Bool) (i : I) : ℚ := if t i then 1 else -1

def flipAt (i : I) (t : I → Bool) : I → Bool :=
  fun j => if j = i then !(t j) else t j

omit [Fintype I] in
theorem flip_twice (i : I) (t : I → Bool) : flipAt i (flipAt i t) = t := by
  funext j
  by_cases h : j = i <;> simp [flipAt, h]

def swapTables (i : I) : Equiv (I → Bool) (I → Bool) :=
  ⟨flipAt i, flipAt i, flip_twice i, flip_twice i⟩

def force (i : I) (t : I → Bool) : I → Bool :=
  fun j => if j = i then true else t j

-- The programmed table has twice the original weight at each accepting position.
theorem forced_sum (f : (I → Bool) → ℚ) (i : I) :
    (∑ t, f (force i t)) = ∑ t, (1 + sign t i) * f t := by
  have perm := (swapTables i).sum_comp (fun t => (1 + sign t i) * f t)
  have point (t : I → Bool) :
      (1 + sign t i) * f t + (1 + sign (swapTables i t) i) * f (swapTables i t) =
      2 * f (force i t) := by
    cases h : t i
    · have eq : force i t = swapTables i t := by
        funext j
        by_cases hj : j = i <;> simp [swapTables, flipAt, force, hj, h]
      rw [eq]
      simp [sign, h, swapTables, flipAt, one_add_one_eq_two]
    · have eq : force i t = t := by
        funext j
        by_cases hj : j = i <;> simp [force, hj, h]
      rw [eq]
      simp [sign, h, swapTables, flipAt, one_add_one_eq_two]
  have hs := Finset.sum_congr (s₁ := Finset.univ) rfl (fun t _ => point t)
  rw [Finset.sum_add_distrib, ← Finset.mul_sum] at hs
  linarith

theorem correlation (i j : I) :
    (∑ t : I → Bool, sign t i * sign t j) =
      if j = i then (Fintype.card (I → Bool) : ℚ) else 0 := by
  by_cases h : j = i
  · subst j
    have sq1 (t : I → Bool) : sign t i * sign t i = 1 := by
      cases e : t i <;> simp [sign, e]
    simp [sq1]
  · simp only [h, ↓reduceIte]
    have perm := (swapTables i).sum_comp (fun t => sign t i * sign t j)
    have neg (t : I → Bool) : sign (swapTables i t) i * sign (swapTables i t) j =
        -(sign t i * sign t j) := by
      cases e : t i <;> cases b : t j <;> simp [sign, swapTables, flipAt, e, h, b]
    simp only [neg, Finset.sum_neg_distrib] at perm
    linarith

-- Sum of signs is twice the number of accepting positions minus the table size.
def excess (t : I → Bool) := ∑ i, sign t i

theorem moment :
    (∑ t : I → Bool, excess t ^ 2) =
      (Fintype.card I : ℚ) * Fintype.card (I → Bool) := by
  simp only [excess, sq, Finset.sum_mul_sum]
  rw [Finset.sum_comm]
  have one (i : I) :
      (∑ t : I → Bool, ∑ j : I, sign t i * sign t j) =
      (Fintype.card (I → Bool) : ℚ) := by
    rw [Finset.sum_comm]
    simp [correlation]
  simp [one]

-- Divide by (2 * card I * card tables)^2 for squared total variation.
theorem table_bound :
    (∑ t : I → Bool, |excess t|)^2 ≤
      (Fintype.card (I → Bool) : ℚ)^2 * (Fintype.card I : ℚ) := by
  have cs := Finset.sum_sq_le_sum_mul_sum_of_sq_le_mul
    (r := fun t : I → Bool => |excess t|) (f := fun _ => (1 : ℚ))
    (g := fun t => excess t ^ 2) univ
    (fun _ _ => zero_le_one) (fun _ _ => sq_nonneg _) (fun _ _ => by simp)
  rw [moment] at cs
  simpa only [Finset.sum_const, Finset.card_univ, nsmul_eq_mul, mul_one, one_mul,
    sq, mul_assoc, mul_comm, mul_left_comm] using cs

#print axioms forced_sum
#print axioms correlation
#print axioms moment
#print axioms table_bound
end FreshTable
