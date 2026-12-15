/-!
Two evaluations for the circuit rewrite on page 5.

Split the straight-line program immediately after h (or use all the
gates if h is an input). Within the suffix, none names the distinguished
wire h. Other inputs and gate outputs have named registers. A copy or
constant is a free wire, so no renumbering is needed.

Theorems guarded and descent check the suffix transformation. The proof
that the graph supplies the required frontier, and the further cleaning
and graph recursion, are in the accompanying note.
-/
set_option autoImplicit false
namespace Frontier

abbrev Env := Nat → Bool
abbrev Wire := Option Nat

def val (h : Bool) (s : Env) : Wire → Bool
  | none => h
  | some i => s i

inductive Gate
  | neg (a : Wire)
  | meet (a b : Wire)
  | join (a b : Wire)
open Gate

def eval (h : Bool) (s : Env) : Gate → Bool
  | neg a => !(val h s a)
  | meet a b => val h s a && val h s b
  | join a b => val h s a || val h s b

def reads : Gate → Bool
  | neg a => a.isNone
  | meet a b | join a b => a.isNone || b.isNone

inductive Op
  | paid (g : Gate)
  | alias (i : Nat)
  | bit (v : Bool)
open Op

def cost : Op → Nat
  | paid _ => 1
  | _ => 0

def runOp (h : Bool) (s : Env) : Op → Bool
  | paid g => eval h s g
  | alias i => s i
  | bit v => v

theorem paid_eval (h : Bool) (s : Env) (g : Gate) :
    runOp h s (paid g) = eval h s g := rfl

theorem paid_cost (g : Gate) : cost (paid g) = 1 := rfl

/-- One pass of constant propagation on all direct readers of h. -/
def cut (v : Bool) : Gate → Op
  | neg none => bit (!v)
  | meet none none | join none none => bit v
  | meet none (some i) | meet (some i) none => if v then alias i else bit false
  | join none (some i) | join (some i) none => if v then bit true else alias i
  | g => paid g

theorem cut_eval (v h : Bool) (s : Env) (g : Gate) :
    runOp h s (cut v g) = eval v s g := by
  cases g with
  | neg a => cases a <;> rfl
  | meet a b | join a b => cases a <;> cases b <;> cases v <;>
      simp [cut, runOp, eval, val]

theorem cut_cost (v : Bool) (g : Gate) :
    cost (cut v g) + (reads g).toNat = 1 := by
  cases g with
  | neg a => cases a <;> rfl
  | meet a b | join a b => cases a <;> cases b <;> cases v <;> rfl

abbrev Code := List (Nat × Gate)
def put (s : Env) (i : Nat) (v : Bool) : Env :=
  fun j => if j == i then v else s j

def execute (f : Gate → Op) (h : Bool) : Code → Env → Env
  | [], s => s
  | (i, g) :: rest, s => execute f h rest (put s i (runOp h s (f g)))

theorem execute_cut (v h : Bool) (p : Code) (s : Env) :
    execute (cut v) h p s = execute paid v p s := by
  induction p generalizing s with
  | nil => rfl
  | cons z r ih =>
    rcases z with ⟨i,g⟩
    simp only [execute, cut_eval, ih, paid_eval]

/-- The OR guard uses h for v=false and its complement for v=true. -/
def guard (v h : Bool) := h != v

theorem guarded (v h : Bool) (p : Code) (s : Env) (out : Nat)
    (absorbing : h ≠ v → execute paid h p s out = true) :
    (execute (cut v) h p s out || guard v h) = execute paid h p s out := by
  by_cases e : h = v
  · subst h
    simp [execute_cut, guard]
  · simp [guard, e, absorbing e]

def cells (f : Gate → Op) : Code → Nat
  | [] => 0
  | (_,g) :: rest => cost (f g) + cells f rest

def readers : Code → Nat
  | [] => 0
  | (_,g) :: rest => (reads g).toNat + readers rest

theorem removed (v : Bool) (p : Code) :
    cells (cut v) p + readers p = p.length := by
  induction p with
  | nil => rfl
  | cons z r ih =>
    rcases z with ⟨i,g⟩
    simp only [cells, readers, List.length_cons]
    have := cut_cost v g
    omega

/-- Count paid gates that differ on the two executions. -/
def gaps (f : Gate → Op) (h : Bool) : Code → Env → Env → Nat
  | [], _, _ => 0
  | (i,g) :: rest, s, t =>
    let a := runOp h s (f g)
    let b := runOp h t (f g)
    (if a = b then 0 else cost (f g)) +
      gaps f h rest (put s i a) (put t i b)

/-- Does a direct reader differ on the two original executions? -/
def exposed (v : Bool) : Code → Env → Env → Prop
  | [], _, _ => False
  | (i,g) :: rest, s, t =>
    let a := eval v s g
    let b := eval v t g
    (reads g = true ∧ a ≠ b) ∨ exposed v rest (put s i a) (put t i b)

theorem compare (v : Bool) (p : Code) (s t : Env) :
    gaps (cut v) v p s t ≤ gaps paid v p s t ∧
    (exposed v p s t → gaps (cut v) v p s t < gaps paid v p s t) := by
  induction p generalizing s t with
  | nil => simp [gaps, exposed]
  | cons z r ih =>
    rcases z with ⟨i,g⟩
    specialize ih (put s i (eval v s g)) (put t i (eval v t g))
    simp only [gaps, exposed, cut_eval, paid_eval, paid_cost]
    have hc := cut_cost v g
    cases hg : reads g <;> simp [hg] at hc ⊢ <;>
      by_cases he : eval v s g = eval v t g <;> simp [he, hc] at ih ⊢ <;>
        first | exact ih | omega

/-- The prefix is unchanged. At the two test inputs the guard and
both final outputs are zero, so the appended gates cost no gaps. -/
theorem descent (v : Bool) (p : Code) (s t : Env) (out : Nat)
    (zeroS : execute paid v p s out = false)
    (zeroT : execute paid v p t out = false)
    (enough : 1 + v.toNat ≤ readers p)
    (front : exposed v p s t) :
    cells (cut v) p + (1 + v.toNat) ≤ p.length ∧
    (execute (cut v) v p s out || guard v v) = false ∧
    (execute (cut v) v p t out || guard v v) = false ∧
    gaps (cut v) v p s t < gaps paid v p s t := by
  refine ⟨?_, ?_, ?_, (compare v p s t).2 front⟩
  · have := removed v p
    omega
  · simp [guard, execute_cut, zeroS]
  · simp [guard, execute_cut, zeroT]

end Frontier

#print axioms Frontier.cut_eval
#print axioms Frontier.cut_cost
#print axioms Frontier.execute_cut
#print axioms Frontier.guarded
#print axioms Frontier.removed
#print axioms Frontier.compare
#print axioms Frontier.descent
