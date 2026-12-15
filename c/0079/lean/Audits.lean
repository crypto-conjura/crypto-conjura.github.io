import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Data.Finset.Card
import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Linarith

/-! Finite parts of the one-message audit note.
Entropy identities and the continuous noise integral are separate arguments. -/
namespace Audits
noncomputable section

inductive Cube : ℕ → Type
  | point : Cube 0
  | step {n : ℕ} (b : Bool) (x : Cube n) : Cube (n+1)

def face {n : ℕ} (b : Bool) (f : Cube (n+1) → ℝ) : Cube n → ℝ :=
  fun x => f (.step b x)

def avg : (n : ℕ) → (Cube n → ℝ) → ℝ
  | 0, f => f .point
  | n+1, f => (avg n (face false f) + avg n (face true f))/2

/-- Expected sum of squared *full* flip differences. -/
def cost : (n : ℕ) → (Cube n → ℝ) → ℝ
  | 0, _ => 0
  | n+1, f => (cost n (face false f) + cost n (face true f))/2 +
      avg n (fun x => (face false f x - face true f x)^2)

theorem diffSq (n : ℕ) (f g : Cube n → ℝ) :
    (avg n f - avg n g)^2 ≤ avg n (fun x => (f x - g x)^2) := by
  induction n with
  | zero => simp [avg]
  | succ n ih =>
    have l := ih (face false f) (face false g)
    have r := ih (face true f) (face true g)
    simp only [avg]
    unfold face at l r ⊢
    nlinarith [sq_nonneg ((avg n (fun x => f (.step false x)) -
      avg n (fun x => g (.step false x))) -
      (avg n (fun x => f (.step true x)) - avg n (fun x => g (.step true x))))]

theorem poincare (n : ℕ) (f : Cube n → ℝ) :
    4 * (avg n (fun x => (f x)^2) - (avg n f)^2) ≤ cost n f := by
  induction n with
  | zero => simp [avg, cost]
  | succ n ih =>
    have l := ih (face false f)
    have r := ih (face true f)
    have d := diffSq n (face false f) (face true f)
    simp only [avg, cost]
    unfold face at l r d ⊢
    linarith

/-- Charge a positive entropy drop to the bit learned by extending both views. -/
theorem positiveCharge (a b joint : ℝ)
    (ha : joint ≤ a) (hb : joint ≤ b) (bit : a-joint ≤ 1) :
    (max (a-b) 0)^2 ≤ a-joint := by
  have z : 0 ≤ max (a-b) 0 := le_max_right _ _
  have t : max (a-b) 0 ≤ a-joint := max_le (by linarith) (by linarith)
  nlinarith [mul_le_mul_of_nonneg_left (t.trans bit) z]

/-- The squared gradients fit simultaneously if the drops fit the entropy budget. -/
theorem budget (gains : List (ℝ × ℝ × ℝ)) (bound : ℝ)
    (h : ∀ t ∈ gains, t.2.2 ≤ t.1 ∧ t.2.2 ≤ t.2.1 ∧ t.1-t.2.2 ≤ 1)
    (cap : (gains.map (fun t => t.1-t.2.2)).sum ≤ bound) :
    (gains.map (fun t => (max (t.1-t.2.1) 0)^2)).sum ≤ bound := by
  induction gains generalizing bound with
  | nil => exact cap
  | cons t ts ih =>
    obtain ⟨a,b,c⟩ := h t (by simp)
    have r := ih (bound-(t.1-t.2.2)) (fun u hu => h u (by simp [hu]))
      (by simp only [List.map_cons, List.sum_cons] at cap; linarith)
    simp only [List.map_cons, List.sum_cons]
    linarith [positiveCharge _ _ _ a b c]

/-- If a real quantity is clamped to a subinterval, a positive
drop can only get smaller. -/
theorem clipped (a b low high : ℝ) :
    max (min high (max low a) - min high (max low b)) 0 ≤ max (a-b) 0 := by
  have aux : max low a ≤ max low b + max (a-b) 0 := by
    apply max_le
    · linarith [le_max_left low b, le_max_right (a-b) 0]
    · linarith [le_max_right low b, le_max_left (a-b) 0]
  refine max_le ?_ (le_max_right _ _)
  by_cases h : high ≤ max low b
  · rw [min_eq_left h]
    linarith [min_le_left high (max low a), le_max_right (a-b) 0]
  · rw [min_eq_right (le_of_not_ge h)]
    linarith [min_le_right high (max low a)]

/-- A one-bit jump from either extreme has zero clamped gradient. -/
theorem flat (a b low high : ℝ) (p : a-b ≤ 1) (q : b-a ≤ 1)
    (outer : a ≤ low-1 ∨ high+1 ≤ a) :
    min high (max low a) = min high (max low b) := by
  rcases outer with l | r
  · rw [max_eq_left (show a ≤ low by linarith), max_eq_left (show b ≤ low by linarith)]
  · rw [min_eq_left (show high ≤ max low a by linarith [le_max_right low a]),
        min_eq_left (show high ≤ max low b by linarith [le_max_right low b])]

/-- The scalar log estimate in Section 5, with x and y the positive
fourth roots of two probabilities. Multiplying through by y² avoids division. -/
theorem posterior (x y : ℝ) (hx : 0 < x) (hy : 0 < y) (ux : x ≤ 1) (uy : y ≤ 1) :
    x^4 * Real.log (x^4 / y^4)^2 * y^2 ≤ 16 * (x^2 - y^2)^2 := by
  have aux (z w : ℝ) (hz : 0 < z) (hw : 0 < w) :
      w * (Real.log z - Real.log w) ≤ z - w := by
    have h := Real.log_le_sub_one_of_pos (div_pos hz hw)
    rw [Real.log_div hz.ne' hw.ne'] at h
    have k := (le_div_iff₀ hw).mp (show Real.log z - Real.log w + 1 ≤ z / w by linarith)
    linarith
  have a := aux x y hx hy
  have b := aux y x hy hx
  rw [Real.log_div (pow_ne_zero 4 hx.ne') (pow_ne_zero 4 hy.ne'),
      Real.log_pow, Real.log_pow]
  norm_num
  rcases le_total y x with h | h
  · have c : 0 ≤ x^2 * y * (Real.log x - Real.log y) :=
      mul_nonneg (mul_nonneg (sq_nonneg _) hy.le)
        (sub_nonneg.mpr (Real.log_le_log hy h))
    have t : x^2 * y * (Real.log x - Real.log y) ≤ x^2-y^2 := by
      have r : x^2 ≤ x+y := by nlinarith
      linarith [mul_le_mul_of_nonneg_left a (sq_nonneg x),
        mul_le_mul_of_nonneg_right r (sub_nonneg.mpr h)]
    linarith [mul_self_le_mul_self c t]
  · have c : 0 ≤ x^2 * y * (Real.log y - Real.log x) :=
      mul_nonneg (mul_nonneg (sq_nonneg _) hy.le)
        (sub_nonneg.mpr (Real.log_le_log hx h))
    have t : x^2 * y * (Real.log y - Real.log x) ≤ y^2-x^2 := by
      have r : x*y ≤ x+y := by nlinarith
      linarith [mul_le_mul_of_nonneg_left b (mul_pos hx hy).le,
        mul_le_mul_of_nonneg_right r (sub_nonneg.mpr h)]
    linarith [mul_self_le_mul_self c t]

section Binding
variable {I : Type} [DecidableEq I] {A : Type}
variable (C : Set (I → A)) (z : I → A)

/-- The observed coordinates determine a codeword and still do after a deletion. -/
def robust (S : Finset I) (u : I → A) : Prop :=
  u ∈ C ∧ (∀ i ∈ S, u i = z i) ∧
    ∀ j : I, ∀ v ∈ C, (∀ i ∈ S, i ≠ j → v i = z i) → v = u

theorem inconsistent {S : Finset I} {u : I → A} {j : I}
    (h : robust C z S u) (diff : u j ≠ z j) :
    ¬∃ v ∈ C, ∀ i ∈ insert j S, v i = z i := by
  rintro ⟨v,hv,eq⟩
  have e := h.2.2 j v hv (fun i hi _ => eq i (Finset.mem_insert_of_mem hi))
  subst v
  exact diff (eq j (Finset.mem_insert_self _ _))

/-- Adding a mismatching coordinate to a robust pattern has a unique preimage. -/
theorem uniqueSource {S T : Finset I} {u v : I → A} {j k : I}
    (h : robust C z S u) (g : robust C z T v)
    (diff : u j ≠ z j) (other : v k ≠ z k)
    (equal : insert j S = insert k T) : S = T := by
  have vu : v = u := by
    apply h.2.2 k v g.1
    intro i hi ne
    have mem : i ∈ insert j S := Finset.mem_insert_of_mem hi
    rw [equal] at mem
    exact g.2.1 i ((Finset.mem_insert.mp mem).resolve_left ne)
  subst v
  have jk : j = k := by
    have mem : j ∈ insert k T := equal ▸ Finset.mem_insert_self _ _
    exact (Finset.mem_insert.mp mem).resolve_right (fun hj => diff (g.2.1 j hj))
  subst k
  have js : j ∉ S := fun hj => diff (h.2.1 j hj)
  have jt : j ∉ T := fun hj => other (g.2.1 j hj)
  simpa [js,jt] using congrArg (fun U => Finset.erase U j) equal

theorem half (eligible accepted : Finset (Finset I))
    (sub : accepted ⊆ eligible) (word : Finset I → I → A) (bad : Finset I → I)
    (hs : ∀ S ∈ accepted, robust C z S (word S))
    (diff : ∀ S ∈ accepted, word S (bad S) ≠ z (bad S))
    (up : ∀ S ∈ accepted, insert (bad S) S ∈ eligible) :
    2 * accepted.card ≤ eligible.card := by
  have hcard : accepted.card ≤ (eligible \ accepted).card := by
    apply Finset.card_le_card_of_injOn (fun S => insert (bad S) S)
    · intro S hS
      apply Finset.mem_sdiff.mpr
      refine ⟨up S hS, ?_⟩
      intro h
      have e := hs _ h
      exact inconsistent C z (hs S hS) (diff S hS) ⟨_, e.1, e.2.1⟩
    · intro S hS T hT e
      exact uniqueSource C z (hs S hS) (hs T hT) (diff S hS) (diff T hT) e
  rw [Finset.card_sdiff_of_subset sub] at hcard
  omega
end Binding

#print axioms diffSq
#print axioms poincare
#print axioms positiveCharge
#print axioms budget
#print axioms clipped
#print axioms flat
#print axioms posterior
#print axioms inconsistent
#print axioms uniqueSource
#print axioms half
end
end Audits
