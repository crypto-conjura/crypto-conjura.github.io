import Mathlib.LinearAlgebra.FiniteDimensional.Lemmas
import Mathlib.Tactic.Linarith

/-!
Finite lemmas for c/0044, pages 2 and 3. A normalized prediction
witness is a solution of the past equations with scale coordinate
one. At first activation use the unit vector of the unused scale
coordinate. Existence of these witnesses in the application, the
factorization and the interpolation argument are in the paper.
-/
namespace ImagePrediction
open Module
variable {K V : Type*} [Field K] [AddCommGroup V] [Module K V]
  [FiniteDimensional K V]

theorem rank_loss (S T : Submodule K V) (L z : V →ₗ[K] K)
    (v : V) (p y : K) (hST : T ≤ S)
    (old : v ∈ S) (unit : z v = 1) (guess : L v = p)
    (row : ∀ w ∈ T, L w = y * z w) (miss : p ≠ y) :
    finrank K T < finrank K S := by
  apply Submodule.finrank_lt_finrank_of_lt
  refine lt_of_le_not_ge hST ?_
  intro rev
  have h := row v (rev old)
  rw [unit, mul_one, guess] at h
  exact miss h

theorem clean [DecidableEq K] (S : ℕ → Submodule K V)
    (L z : ℕ → V →ₗ[K] K) (p y : ℕ → K)
    (M : ℕ) (nested : ∀ i < M, S (i+1) ≤ S i)
    (witness : ∀ i < M, p i ≠ y i →
      (∃ v ∈ S i, z i v = 1 ∧ L i v = p i) ∧
      (∀ w ∈ S (i+1), L i w = y i * z i w))
    (survives : ∃ w ∈ S M, w ≠ 0) :
    ∑ i ∈ Finset.range M, (if p i = y i then 0 else 1 : ℕ) < finrank K V := by
  have bound : ∀ j ≤ M,
      (∑ i ∈ Finset.range j, (if p i = y i then 0 else 1 : ℕ))
      + finrank K (S j) ≤ finrank K V := by
    intro j
    induction j with
    | zero =>
      intro _
      simpa using (Submodule.finrank_strictMono.monotone
        (show S 0 ≤ ⊤ from le_top))
    | succ i ih =>
      intro h
      have hi : i < M := h
      have prev := ih hi.le
      rw [Finset.sum_range_succ]
      split
      · have he := Submodule.finrank_strictMono.monotone (nested i hi)
        omega
      · rename_i hp
        obtain ⟨⟨v, hv, hu, hg⟩, hr⟩ := witness i hi hp
        have hd := rank_loss (S i) (S (i+1)) (L i) (z i) v (p i) (y i)
          (nested i hi) hv hu hg hr hp
        omega
  obtain ⟨u, hu, hn⟩ := survives
  have hs : (⊥ : Submodule K V) < S M := by
    refine lt_of_le_not_ge bot_le ?_
    intro h
    have hz : u ∈ (⊥ : Submodule K V) := h hu
    exact hn (by simpa using hz)
  have hd := Submodule.finrank_lt_finrank_of_lt hs
  rw [finrank_bot] at hd
  have h := bound M le_rfl
  omega

-- One step in the binomial domination. A and B bound the conditional
-- chance of acceptance after a correct prediction and a mistake.
theorem mix {A B a b p τ : ℚ} (ha : a ≤ A) (hb : b ≤ B) (h : B ≤ A)
    (lo : τ ≤ p) (pos : 0 ≤ p) (hi : p ≤ 1) :
    (1-p)*a + p*b ≤ (1-τ)*A + τ*B := by
  nlinarith [mul_nonneg (sub_nonneg.mpr hi) (sub_nonneg.mpr ha),
    mul_nonneg pos (sub_nonneg.mpr hb),
    mul_nonneg (sub_nonneg.mpr lo) (sub_nonneg.mpr h)]

theorem cover {t n b M g : ℕ} (ht : 40*(n+1)+39*b ≤ t)
    (hM : t ≤ M + 39*b) (hg : 40*g ≤ M) :
    20*(n+1+g) ≤ M := by omega

#print axioms rank_loss
#print axioms clean
#print axioms mix
#print axioms cover
end ImagePrediction
