import Mathlib.Data.Fintype.BigOperators
import Mathlib.Algebra.Order.BigOperators.Expect
import Mathlib.Algebra.Order.BigOperators.Ring.Finset
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Ring
import Mathlib.Tactic.Linarith

/-!
AICR 0054 and 0055. Theorems on honest support, public projection,
the two simulated views, hybrid sums and signed scores. We do not
formalize efficient computation or asymptotic security.
-/
open Finset
open scoped BigOperators
namespace PublicLabels

section Support
-- R is the original setup tape, U the independent auxiliary setup tape.
-- Encrypt an entire serialized key with tape W. Correctness must hold
-- for every tape, including distinct tapes yielding the same public key.
variable {R U W S P D Q C : Type}
variable (gen : R → S × P) (aux : U → D × Q)
    (lockKey : Q → S → W → C) (readKey : D → C → S)

def tag (s : S) (u : U) (w : W) : Q × C :=
  ((aux u).2, lockKey (aux u).2 s w)

def secret (a : R × U × W) : S × Q × C :=
  ((gen a.1).1, tag aux lockKey (gen a.1).1 a.2.1 a.2.2)

def publicPart (a : R × U × W) : P × Q × C :=
  ((gen a.1).2, tag aux lockKey (gen a.1).1 a.2.1 a.2.2)

theorem binding (ok : ∀ u s w, readKey (aux u).1 (lockKey (aux u).2 s w) = s)
    {s s' : S} {u u' : U} {w w' : W}
    (eq : tag aux lockKey s u w = tag aux lockKey s' u' w') : s = s' := by
  have key : (aux u).2 = (aux u').2 := congrArg Prod.fst eq
  have ct : lockKey (aux u).2 s w = lockKey (aux u').2 s' w' := congrArg Prod.snd eq
  calc
    s = readKey (aux u).1 (lockKey (aux u).2 s w) := (ok u s w).symm
    _ = readKey (aux u).1 (lockKey (aux u).2 s' w') := by rw [ct, key]
    _ = s' := ok u s' w'

-- The domain excludes the discarded randomness. Generation can be many-to-one.
theorem projection (ok : ∀ u s w, readKey (aux u).1 (lockKey (aux u).2 s w) = s) :
    Set.InjOn Prod.snd (Set.range (secret gen aux lockKey)) := by
  rintro _ ⟨a, rfl⟩ _ ⟨b, rfl⟩ e
  exact Prod.ext (binding aux lockKey readKey ok
    (u := a.2.1) (u' := b.2.1) (w := a.2.2) (w' := b.2.2)
    (s := (gen a.1).1) (s' := (gen b.1).1) e) e

theorem outside (s t : S) (different : s ≠ t) (z : Q × C) :
    (s,z) ≠ (t,z) ∧ (s,z).2 = (t,z).2 :=
  ⟨fun e => different (congrArg Prod.fst e), rfl⟩

-- Pointwise in the coins, including any polynomial vector of fresh copies.
theorem self_view {Y : Type} (enc : (P × Q × C) → (Q × C) → Y)
    (a : R × U × W) :
    enc (publicPart gen aux lockKey a) (secret gen aux lockKey a).2 =
    enc (publicPart gen aux lockKey a) (publicPart gen aux lockKey a).2 := rfl

-- Simulate both sides of the hybrid with only the partner public key
-- and the vector challenge for the last edge. Coins are implicit in e and f.
def simulate {A Y Z : Type} (p : A) (q : P × Q × C)
    (e : A → (Q × C) → Y) (last : Z) :=
  (p, q, e p q.2, last)

theorem cycle_view {A Y Z X : Type} (p : A) (e : A → (Q × C) → Y)
    (f : (P × Q × C) → X → Z) (x : X) (a : R × U × W) :
    let q := publicPart gen aux lockKey a
    (p, q, e p (secret gen aux lockKey a).2, f q x) =
    simulate p q e (f q x) := rfl

-- A wrapped evaluator ignores the tag for every admissible tuple.
theorem eval_all {M Y X N : Type} (dec : S → Y → M) (ev : P → X → Y)
    (vecDec : S → X → N) (gate : N → M) (legal : S → X → Prop)
    (commutes : ∀ r c, legal (gen r).1 c →
      dec (gen r).1 (ev (gen r).2 c) = gate (vecDec (gen r).1 c))
    (a : R × U × W) (c : X) (h : legal (secret gen aux lockKey a).1 c) :
    dec (secret gen aux lockKey a).1 (ev (publicPart gen aux lockKey a).1 c) =
      gate (vecDec (secret gen aux lockKey a).1 c) := commutes a.1 c h
end Support

-- Switching coordinates one at a time.
theorem telescoping (v : ℕ → ℝ) (n : ℕ) :
    ∑ i ∈ Finset.range n, (v i - v (i+1)) = v 0 - v n := by
  induction n with
  | zero => simp
  | succ n ih => rw [sum_range_succ, ih]; ring

section Scores
variable {H T : Type} [Fintype H] [Fintype T] [Nonempty T]

-- On a good sample the candidate always recovers the bit. No test
-- for membership in the good set is required by the two trials.
theorem score_bound (good : H → Prop) [DecidablePred good]
    (f : H → T → ℝ) (correct : ∀ h, good h → ∀ i, f h i = 1) :
    (𝔼 h : H, (if good h then 1 else 0 : ℝ)) ≤
      𝔼 h : H, 𝔼 i : T, 𝔼 j : T, f h i * f h j := by
  apply Finset.expect_le_expect
  intro h _
  simp_rw [← Finset.mul_expect, ← Finset.expect_mul]
  by_cases hg : good h
  · simp [hg, correct h hg]
  · simpa [hg] using mul_self_nonneg (𝔼 i : T, f h i)
end Scores

#print axioms binding
#print axioms projection
#print axioms outside
#print axioms self_view
#print axioms cycle_view
#print axioms eval_all
#print axioms telescoping
#print axioms score_bound
end PublicLabels
