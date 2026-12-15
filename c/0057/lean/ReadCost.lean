import Mathlib.Algebra.Group.Hom.Defs
import Mathlib.Algebra.Field.Basic
import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Ring

import Mathlib.Tactic.Linarith

/-!
Finite lemmas for the VOLE note. We check the incomparable subsets,
the uniform hybrid count with measure-preserving swaps, the empirical
collision estimate, the simultaneous prediction bound, and the final
summation. The games, reductions and runtimes remain informal.
-/
namespace Replication
section Antichain
variable {C A B F I J : Type} [AddCommGroup C] [AddCommGroup A]
    [AddCommGroup B] [Field F]

theorem two_equations {x y : F} (hxy : x ≠ y)
    {u v u' v' : J → F}
    (hx : ∀ j, v j + x * u j = v' j + x * u' j)
    (hy : ∀ j, v j + y * u j = v' j + y * u' j) : u = u' := by
  funext j
  apply mul_left_cancel₀ (sub_ne_zero.mpr hxy)
  calc
    (x-y) * u j = (v j + x * u j) - (v j + y * u j) := by ring
    _ = (v' j + x * u' j) - (v' j + y * u' j) := by rw [hx j, hy j]
    _ = (x-y) * u' j := by ring

theorem incomparable
    (a : C →+ A) (b : I → C →+ B) (u v : A → J → F)
    (delta : I → B → F) (w : I → B → J → F)
    (correct : ∀ i c j, v (a c) j + delta i (b i c) * u (a c) j = w i (b i c) j)
    (privateU : ∀ i c, ∃ d, b i d = b i c ∧ u (a d) ≠ u (a c))
    {i k : I} {c e : C} (same : a c = a e)
    (different : delta i (b i c) ≠ delta k (b k e)) :
    ¬ (∀ d f, b k d = b k f → b i d = b i f) := by
  intro nested
  obtain ⟨d, hd, hu⟩ := privateU k e
  have hs : a (d - e + c) = a d := by
    rw [map_add, map_sub, same, sub_add_cancel]
  have hr : b i (d - e + c) = b i c := by
    rw [map_add, map_sub, nested d e hd, sub_self, zero_add]
  apply hu
  apply two_equations (v := v (a d)) (v' := v (a e)) different
  · intro j
    have h := correct i (d - e + c) j
    rw [hs, hr] at h
    rw [h, ← same, correct i c j]
  · intro j
    have h := correct k d j
    rw [hd] at h
    rw [h, correct k e j]
end Antichain

open Finset

section Resample
variable {Ω I Y : Type} [Fintype Ω] [DecidableEq Y]

def mismatches (f g : Ω → Y) : ℕ :=
  ∑ x, if f x = g x then 0 else 1

def walk (ops : I → Equiv.Perm Ω) (l : List I) (x : Ω) : Ω :=
  l.foldl (fun z i => ops i z) x

/-- The space consists of a uniform pair of completions on a fixed
receiver transcript. Each exchange preserves the uniform counting law.
The last hypothesis says that processing all hidden positions replaces
the first completion by the second, as observed by f. -/
theorem replacement (ops : I → Equiv.Perm Ω) (l : List I) (f g : Ω → Y)
    (finish : ∀ x, f (walk ops l x) = g x) :
    mismatches f g ≤ (l.map (fun i => mismatches f (f ∘ ops i))).sum := by
  have aux (r : List I) :
      mismatches f (f ∘ walk ops r) ≤
        (r.map (fun i => mismatches f (f ∘ ops i))).sum := by
    induction r with
    | nil => simp [mismatches, walk]
    | cons i t ih =>
      rw [List.map_cons, List.sum_cons]
      apply le_trans _ (Nat.add_le_add_left ih _)
      have perm : mismatches f (f ∘ walk ops t) =
          ∑ x, if f (ops i x) = f (walk ops t (ops i x)) then 0 else 1 := by
        exact (Equiv.sum_comp (ops i)
          (fun z => if f z = f (walk ops t z) then 0 else (1 : ℕ))).symm
      rw [perm]
      unfold mismatches
      rw [← sum_add_distrib]
      apply sum_le_sum
      intro x _
      have step : walk ops (i :: t) x = walk ops t (ops i x) := rfl
      simp only [Function.comp_apply, step]
      split <;> split <;> split <;> first | omega | (exfalso; solve_by_elim [Eq.trans])
  have same : f ∘ walk ops l = g := funext finish
  exact same ▸ aux l
end Resample

section Empirical
variable {Y : Type} [Fintype Y]

/-- For any empirical histogram, the disagreement fraction of two draws
with replacement is at most 1 - 1/s. The displayed form clears s. -/
theorem disagreement (p : Y → ℝ) (norm : ∑ y, p y = 1) :
    (Fintype.card Y : ℝ) * (1 - ∑ y, (p y)^2) ≤ (Fintype.card Y : ℝ) - 1 := by
  have h : 0 ≤ ∑ i, ∑ j, (p i - p j)^2 :=
    sum_nonneg (fun _ _ => sum_nonneg (fun _ _ => sq_nonneg _))
  simp only [sub_sq, sum_add_distrib, sum_sub_distrib, ← mul_sum, ← sum_mul,
    norm, sum_const, card_univ, nsmul_eq_mul] at h
  linarith

/-- k changed labels force k simultaneous guesses for independent scalars. -/
theorem many (q k : ℕ) (hq : 2 ≤ q) (hk : 1 ≤ k) : q*k ≤ q^k := by
  induction k, hk using Nat.le_induction with
  | base => simp
  | succ k hk ih =>
    rw [pow_succ, Nat.mul_succ]
    have h : q ≤ q*k := by simpa using Nat.mul_le_mul_left q hk
    have h' := Nat.mul_le_mul_left (q^k) hq
    omega

theorem score (D z q : ℝ) (k : ℕ) (bound : z ≤ D * k)
    (cap : ∀ r : ℕ, 0 < r → q * r ≤ q^r)
    (d : 0 ≤ D) (pos : 0 ≤ q) : q*z ≤ D * q^k := by
  by_cases h : 0 < k
  · calc
      _ ≤ q * (D * k) := mul_le_mul_of_nonneg_left bound pos
      _ = D * (q * k) := by ring
      _ ≤ _ := mul_le_mul_of_nonneg_left (cap k h) d
  · have : k = 0 := by omega
    simp [this] at bound
    exact (mul_nonpos_of_nonneg_of_nonpos pos bound).trans
      (mul_nonneg d (pow_nonneg pos _))
end Empirical

section Accounting
variable {I : Type} [Fintype I]

/-- a bounds the active-index probabilities, c is their expected
disagreement score on unread indices, b counts jointly read indices.
The parameters e and r already absorb per-index errors. -/
theorem account (q D lower e r : ℝ) (pos : 0 ≤ q)
    (a b c : I → ℝ) (cover : lower ≤ ∑ i, c i)
    (weighted : ∀ i, q * c i ≤ D * a i + e)
    (plain : ∀ i, q * (a i - b i) ≤ a i + r) :
    q * lower ≤ D * ∑ i, a i + Fintype.card I * e ∧
    (q-1) * ∑ i, a i ≤ q * ∑ i, b i + Fintype.card I * r := by
  have w := sum_le_sum (s := univ) (fun i _ => weighted i)
  have p := sum_le_sum (s := univ) (fun i _ => plain i)
  simp only [sum_add_distrib, ← mul_sum, sum_sub_distrib,
    sum_const, card_univ, nsmul_eq_mul] at w p
  exact ⟨(mul_le_mul_of_nonneg_left cover pos).trans w, by linarith⟩
end Accounting
end Replication

#print axioms Replication.incomparable
#print axioms Replication.replacement
#print axioms Replication.disagreement
#print axioms Replication.many
#print axioms Replication.score
#print axioms Replication.account
