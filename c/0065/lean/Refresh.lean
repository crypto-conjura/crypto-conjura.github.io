import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.Analysis.SpecialFunctions.Log.Basic

/-! Finite steps of the public and recipient refresh bounds. The transcript
distribution, oracle experiment and hardness assumption are external. -/
noncomputable section
namespace Refresh
open Finset
variable {Shift Vec Image : Type} [AddCommGroup Vec]

/-- At most L possible openings per public image. For the given construction L=1. -/
theorem zeroCount [Fintype Image] [DecidableEq Image] [DecidableEq Vec] (s : Finset Shift)
    (bits : Shift → Vec) (inj : Function.Injective bits)
    (image : Shift → Image) (opening : Shift → Vec) (fixed : Vec) (L : ℕ)
    (few : ∀ b, ((s.filter (fun a => image a = b)).image opening).card ≤ L)
    (h : ∀ a ∈ s, bits a - opening a = fixed) :
    s.card ≤ L * Fintype.card Image := by
  classical
  have hi : Set.InjOn opening (↑s : Set Shift) := by
    intro a ha b hb hab
    apply inj
    have e := (h a ha).trans (h b hb).symm
    rw [hab] at e
    simpa only [sub_eq_add_neg, add_left_inj] using e
  refine card_le_mul_card_image_of_maps_to (f := image) (t := univ)
    (fun _ _ => mem_univ _) L ?_
  intro b _
  have hs : Set.InjOn opening (↑(s.filter (fun a => image a = b)) : Set Shift) :=
    hi.mono (by intro a ha; exact (mem_filter.mp ha).1)
  simpa only [card_image_of_injOn hs] using few b

/-- A common commitment evaluation gives a kernel vector. -/
theorem kernel [AddCommGroup Image] (B : Vec →+ Image)
    (a b za zb : Vec) (t y : Image)
    (ha : y = t + B (a - za)) (hb : y = t + B (b - zb)) :
    B ((a - za) - (b - zb)) = 0 := by
  rw [map_sub, sub_eq_zero]
  exact add_left_cancel (ha.symm.trans hb)

/-- Two independent completions of one missing address. -/
theorem twoCopies {T : Type} [Fintype T] (w p : T → ℝ)
    (hw : ∀ i, 0 ≤ w i) (total : ∑ i, w i = 1) :
    (∑ i, w i * p i)^2 ≤ ∑ i, w i * (p i)^2 := by
  let m := ∑ i, w i * p i
  have h : 0 ≤ ∑ i, w i * (p i - m)^2 :=
    sum_nonneg fun i _ => mul_nonneg (hw i) (sq_nonneg _)
  have eq (i : T) : w i * (p i - m)^2 =
      w i * (p i)^2 - w i * p i * (2 * m) + w i * m^2 := by ring
  simp_rw [eq] at h
  rw [sum_add_distrib, sum_sub_distrib, ← sum_mul, ← sum_mul, total] at h
  dsimp [m] at h
  nlinarith

/-- If the local opening and public column stay fixed, a change row
    vanishes on that recipient's vector. -/
theorem unchanged {K V : Type} [Field K] [AddCommGroup V] [Module K V]
    (e : V →ₗ[K] K) (a b : V) (t z : K)
    (ha : e a = t - z) (hb : e b = t - z) : e (a - b) = 0 := by
  rw [map_sub, ha, hb, sub_self]

section
variable {K V I : Type} [Field K] [AddCommGroup V] [Module K V]
  [FiniteDimensional K V] [DecidableEq I]

/-- A pivot removes weight at most one and drops the available dimension.
    d i is a row of the change matrix. E j evaluates at the verifier vector. -/
theorem harmonic (s : Finset I) (Q : I → Finset I)
    (d : I → V) (E : I → V →ₗ[K] K)
    (diag : ∀ i, E i (d i) ≠ 0)
    (support : ∀ j i, i ∉ Q j → E j (d i) = 0)
    (U : Submodule K V) (contains : ∀ i ∈ s, d i ∈ U) :
    (∑ j ∈ s, 1 / ((Q j).card : ℝ)) ≤ (Module.finrank K U : ℝ) := by
  induction s using Finset.strongInductionOn generalizing U with
  | _ s ih =>
    rcases s.eq_empty_or_nonempty with h | h
    · simp [h]
    obtain ⟨j, hj, hmin⟩ := s.exists_min_image (fun i => (Q i).card) h
    have self : j ∈ Q j := by
      by_contra he
      exact diag j (support j j he)
    have pos : (0 : ℝ) < (Q j).card := by
      exact_mod_cast card_pos.mpr ⟨j, self⟩
    let W := U ⊓ LinearMap.ker (E j)
    have hlt : W < U := by
      refine lt_of_le_not_ge inf_le_left ?_
      intro hu
      have hd : d j ∈ W := hu (contains j hj)
      exact diag j (LinearMap.mem_ker.mp (Submodule.mem_inf.mp hd).2)
    have smaller : s \ Q j ⊂ s := by
      refine ⟨sdiff_subset, ?_⟩
      intro sub
      exact (mem_sdiff.mp (sub hj)).2 self
    have rem := ih (s \ Q j) smaller W (by
      intro i hi
      obtain ⟨hs, hn⟩ := mem_sdiff.mp hi
      exact Submodule.mem_inf.mpr ⟨contains i hs, LinearMap.mem_ker.mpr (support j i hn)⟩)
    have removed : (∑ i ∈ s ∩ Q j, 1 / ((Q i).card : ℝ)) ≤ 1 := by
      calc
        _ ≤ ∑ _i ∈ s ∩ Q j, 1 / ((Q j).card : ℝ) := by
          apply sum_le_sum
          intro i hi
          exact one_div_le_one_div_of_le pos (by exact_mod_cast hmin i (mem_inter.mp hi).1)
        _ ≤ ∑ _i ∈ Q j, 1 / ((Q j).card : ℝ) :=
          sum_le_sum_of_subset_of_nonneg inter_subset_right (by intros; positivity)
        _ = 1 := by rw [sum_const, nsmul_eq_mul, mul_one_div, div_self pos.ne']
    have dim : (Module.finrank K W : ℝ) + 1 ≤ (Module.finrank K U : ℝ) := by
      exact_mod_cast Nat.succ_le_of_lt (Submodule.finrank_lt_finrank_of_lt hlt)
    rw [← sum_inter_add_sum_sdiff s (Q j)]
    exact (add_le_add removed rem).trans (by rw [add_comm]; exact dim)

/-- Total number of distinct queries counted with self, for any nonempty set. -/
theorem totalCost (s : Finset I) (ne : s.Nonempty) (Q : I → Finset I)
    (d : I → V) (E : I → V →ₗ[K] K)
    (diag : ∀ i, E i (d i) ≠ 0)
    (support : ∀ j i, i ∉ Q j → E j (d i) = 0)
    (U : Submodule K V) (contains : ∀ i ∈ s, d i ∈ U) :
    (s.card : ℝ)^2 ≤ (Module.finrank K U : ℝ) * ∑ i ∈ s, ((Q i).card : ℝ) := by
  have pos : ∀ i ∈ s, 0 < ((Q i).card : ℝ) := by
    intro i _
    have self : i ∈ Q i := by
      by_contra he
      exact diag i (support i i he)
    exact_mod_cast card_pos.mpr ⟨i, self⟩
  apply (div_le_iff₀ (sum_pos pos ne)).mp
  apply le_trans _ (harmonic s Q d E diag support U contains)
  simpa using sq_sum_div_le_sum_sq_div s (fun _ => (1 : ℝ)) pos

end

end Refresh

#print axioms Refresh.zeroCount
#print axioms Refresh.kernel
#print axioms Refresh.twoCopies
#print axioms Refresh.unchanged
#print axioms Refresh.harmonic
#print axioms Refresh.totalCost
