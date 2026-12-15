/-!
Two elementary steps of the stateless auxiliary example (page 5).
The first puts a scheduled stage past any finite threshold in each late
interval. The second compares counts on a rectangle of private tapes.
The oracle constructions and the security arguments remain informal.
-/
set_option autoImplicit false
namespace Window

/-- An index of the form d * (2*k+1) with d = 2^e targets machine e. -/
theorem scheduled (j d start : Nat) (hd : 0 < d) (late : 4 * d ≤ j)
    (ready : 2 * start ≤ j) :
    ∃ i k : Nat, start ≤ i ∧ j ≤ 2*i ∧ i ≤ j ∧ i = d * (2*k+1) := by
  let k := (j-d)/(2*d)
  have h : (j-d) % (2*d) + 2*d*k = j-d := Nat.mod_add_div _ _
  have h' : (j-d) % (2*d) < 2*d := Nat.mod_lt _ (by omega)
  refine ⟨2*d*k+d, k, ?_, ?_, ?_, ?_⟩
  · omega
  · omega
  · omega
  · rw [Nat.mul_add, Nat.mul_one, ← Nat.mul_assoc, Nat.mul_comm d 2]

variable {α : Type}

def total (xs : List α) (f : α → Nat) : Nat :=
  match xs with
  | [] => 0
  | x :: tail => f x + total tail f

/-- Conditional on the transcript, compatible tapes form a rectangle.
A modal Bob key succeeds on at least as many pairs as agree. -/
theorem rectangle (keys : List α) (a b : α → Nat) (mode : α)
    (h : ∀ x, b x ≤ b mode) :
    total keys (fun x => a x * b x) ≤ total keys a * b mode := by
  induction keys with
  | nil => simp [total]
  | cons x xs ih =>
    simp only [total, Nat.add_mul]
    exact Nat.add_le_add (Nat.mul_le_mul_left _ (h x)) ih

end Window
#print axioms Window.scheduled
#print axioms Window.rectangle
