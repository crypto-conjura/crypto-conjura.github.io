import Mathlib.Algebra.Order.Field.Rat
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.LinearCombination

/-!
Logical fragment of Definition 8. A type indexes only efficient
implementations. Each predicate means existence of an efficient breaker.
The later finite estimates take the probabilistic coupling as a hypothesis.
The oracle and computational hardness theorem are not formalized.
-/
namespace Minimality

structure Game where
  Impl : Type
  classicalBreak : Impl → Prop
  quantumBreak : Impl → Prop
  simulation : ∀ i, classicalBreak i → quantumBreak i

def Reduction (F Q : Game) : Prop :=
  ∀ f : Q.Impl, ∃ g : F.Impl, F.classicalBreak g → Q.classicalBreak f

def SecureClassically (Q : Game) : Prop :=
  ∃ f : Q.Impl, ¬ Q.classicalBreak f

def SecureQuantumly (Q : Game) : Prop :=
  ∃ f : Q.Impl, ¬ Q.quantumBreak f

def hiddenBit : Game where
  Impl := Unit
  classicalBreak := fun _ => False
  quantumBreak := fun _ => False
  simulation := fun _ h => h

theorem equivalence (F : Game) (admissible : Game → Prop)
    (h : admissible hiddenBit) :
    (∀ Q : Game, admissible Q → Reduction F Q →
        SecureQuantumly Q → SecureQuantumly F) ↔
    (SecureClassically F → SecureQuantumly F) := by
  constructor
  · rintro transfer ⟨g, hg⟩
    apply transfer hiddenBit h
    · intro _
      exact ⟨g, fun b => (hg b).elim⟩
    · exact ⟨(), fun b => b⟩
  · rintro upgrade Q _ red ⟨f, hf⟩
    obtain ⟨g, hg⟩ := red f
    exact upgrade ⟨g, fun b => hf (Q.simulation f (hg b))⟩

#print axioms equivalence

/-- A chain of conditional lower bounds is enough without independence. -/
theorem chain (a : ℚ) (ha : 0 ≤ a) (p : ℕ → ℚ) (hn : p 0 = 1) (s : ℕ)
    (step : ∀ i < s, a * p i ≤ p (i+1)) : a^s ≤ p s := by
  induction s with
  | zero => simp [hn]
  | succ n ih =>
    rw [pow_succ']
    exact le_trans (mul_le_mul_of_nonneg_left
      (ih (fun i hi => step i (Nat.lt_succ_of_lt hi))) ha) (step n n.lt_succ_self)

/-- Tail recurrence for the number of distinct tables first exposed.
    p t j denotes probability of at least j first exposures by step t. -/
theorem exposure (p : ℕ → ℕ → ℚ) (b : ℚ) (hb : 0 ≤ b)
    (init : ∀ j, p 0 (j+1) = 0) (base : ∀ t, p t 0 ≤ 1)
    (step : ∀ t j, p (t+1) (j+1) ≤ p t (j+1) + p t j * b)
    (t j : ℕ) : p t j ≤ (t*b)^j := by
  induction t generalizing j with
  | zero =>
    cases j with
    | zero => simpa using base 0
    | succ j => simp [init]
  | succ t ih =>
    cases j with
    | zero => simpa using base (t+1)
    | succ j =>
      apply (step t j).trans
      apply (add_le_add (ih (j+1)) (mul_le_mul_of_nonneg_right (ih j) hb)).trans
      rw [pow_succ, ← mul_add, Nat.cast_succ, add_mul, one_mul, pow_succ]
      exact mul_le_mul_of_nonneg_right
        (pow_le_pow_left₀ (by positivity) (le_add_of_nonneg_right hb) j) (by positivity)

/-- After earlier targets, worst-case removal of mass one per target. -/
theorem fresh {N p U i : ℚ} (hN : 0 < N) (hi : 0 ≤ i) (hlt : i < N)
    (hU : i ≤ U) (hp : 128 * U / N ≤ p) :
    64 * U / N ≤ (N*p - i) / (N-i) := by
  apply (div_le_div_iff₀ hN (by linarith : 0 < N-i)).mpr
  have h : 128 * U ≤ p*N := (div_le_iff₀ hN).mp hp
  have hu : 0 ≤ U := hi.trans hU
  nlinarith [mul_le_mul_of_nonneg_left h hN.le, mul_le_mul_of_nonneg_left hU hN.le,
    mul_nonneg hu hN.le, mul_nonneg hu hi]

/-- Uniform exposure of distinct cells, conditional on the previous hits. -/
theorem ratio {N U i : ℚ} (hN : 0 < N) (hi : 0 ≤ i) (hiu : i ≤ U) (hu : U ≤ N) :
    (U-i)/(N-i) ≤ U/N := by
  rcases lt_or_eq_of_le (hiu.trans hu) with h|h
  · apply (div_le_div_iff₀ (by linarith : 0 < N-i) hN).mpr
    nlinarith [mul_le_mul_of_nonneg_left hu hi]
  · rw [h, sub_self, div_zero]
    exact div_nonneg (hi.trans hiu) hN.le

/-- A factor 2^s for the answer strings and another 2^s for descriptions. -/
theorem advice (s : ℕ) {u bad joint : ℚ} (hu : 0 < u)
    (lower : bad * (64*u)^s ≤ joint)
    (upper : joint ≤ (2:ℚ)^s * ((2*u)^s + (2*u)^s)) :
    (2:ℚ)^s * bad ≤ 2 * (1/8:ℚ)^s := by
  apply (mul_le_mul_iff_of_pos_right (pow_pos (show (0:ℚ) < 64*u by positivity) s)).mp
  rw [mul_assoc]
  apply (mul_le_mul_of_nonneg_left (lower.trans upper)
    (show 0 ≤ (2:ℚ)^s by positivity)).trans
  rw [← two_mul]
  have e : (2:ℚ)^s * (2^s * (2 * (2*u)^s)) = 2 * (1/8:ℚ)^s * (64*u)^s := by
    simp only [mul_pow]
    have h : ((1:ℚ)/8)^s * (64:ℚ)^s = (2:ℚ)^s * 2^s * 2^s := by
      rw [← mul_pow, ← mul_pow, ← mul_pow]
      norm_num
    linear_combination -(2*u^s) * h
  exact e.le

#print axioms chain
#print axioms exposure
#print axioms fresh
#print axioms ratio
#print axioms advice
end Minimality
