import Mathlib.Data.Fintype.CardEmbedding
import Mathlib.Data.Fintype.Perm
import Mathlib.Logic.Equiv.Fintype
import Mathlib.Analysis.SpecialFunctions.Log.Basic
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.Ring

/-! Deterministic counting for replaying a single input row of a permutation.
The finite matrix lemma is unconditional. The oracle experiment, extraction
of the matrix and the probability estimates are explained in the manuscript. -/

noncomputable section
namespace RowReplay
open Finset Equiv Function Fintype
open scoped Classical

variable {I : Type} [Fintype I] {m : ℕ}

abbrev Fits (w : I → I → Prop) (p : Perm I) := {a : I // w a (p a)}
abbrev Cell (w : I → I → Prop) := {e : I × I // w e.1 e.2}
abbrev Sample (w : I → I → Prop) (m : ℕ) :=
  (Σ p : Perm I, Fin m ↪ Fits w p) × (Fin m ↪ I)

def change (g f : Fin m ↪ I) : Perm I :=
  Classical.choose (Perm.exists_extending_pair g f g.injective f.injective)

omit [Fintype I] in
theorem changeAt (g f : Fin m ↪ I) (i : Fin m) : change g f (g i) = f i :=
  Classical.choose_spec (Perm.exists_extending_pair g f g.injective f.injective) i

variable (w : I → I → Prop)

def source (x : Sample w m) (i : Fin m) : I := (x.1.2 i).1

def imageCols (x : Sample w m) : Fin m ↪ I where
  toFun i := x.1.1 (source w x i)
  inj' _ _ e := x.1.2.injective (Subtype.ext (x.1.1.injective e))

def record (x : Sample w m) : (Fin m → Cell w) × Perm I :=
  (fun i => ⟨(source w x i, imageCols w x i), (x.1.2 i).2⟩,
    x.1.1.trans (change (imageCols w x) x.2))

omit [Fintype I] in
theorem recover (x : Sample w m) (i : Fin m) :
    (record w x).2 (source w x i) = x.2 i :=
  changeAt (imageCols w x) x.2 i

omit [Fintype I] in
theorem uniqueRecord : Injective (record (m := m) w) := by
  intro x y e
  have he (i : Fin m) := congrArg (fun z => ((Prod.fst z) i).val) e
  have ha (i : Fin m) : source w x i = source w y i := congrArg Prod.fst (he i)
  have hg : imageCols w x = imageCols w y := by
    ext i
    exact congrArg Prod.snd (he i)
  have hf : x.2 = y.2 := by
    ext i
    rw [← recover w x, ← recover w y, e, ha]
  have hp : x.1.1 = y.1.1 := by
    have z : x.1.1.trans (change (imageCols w x) x.2) =
        y.1.1.trans (change (imageCols w y) y.2) := congrArg Prod.snd e
    rw [hg,hf] at z
    ext a
    exact (change (imageCols w y) y.2).injective (DFunLike.congr_fun z a)
  apply Prod.ext _ hf
  rcases x with ⟨⟨p,u⟩,f⟩
  rcases y with ⟨⟨q,v⟩,g⟩
  change p = q at hp
  subst q
  have huv : u = v := by
    ext i
    exact ha i
  rw [huv]

/-- Sum of falling moments of the diagonal over all relabellings,
multiplied by the number of ordered distinct target tuples. -/
theorem diagonal (m : ℕ) :
    (∑ p : Perm I, (Fintype.card (Fits w p)).descFactorial m) *
      (Fintype.card I).descFactorial m ≤
    (Fintype.card (Cell w))^m * (Fintype.card I).factorial := by
  have h := Fintype.card_le_of_injective _ (uniqueRecord (m := m) w)
  simpa only [Sample, Fintype.card_prod, Fintype.card_sigma, Fintype.card_fun,
    Fintype.card_fin, Fintype.card_embedding_eq, Fintype.card_perm] using h

/-- Convert a moment of a count to its falling moment without assuming
independent sampling. -/
theorem ordinary (k m : ℕ) :
    k^m ≤ (2*m)^m + 2^m * k.descFactorial m := by
  by_cases e : k ≤ 2*m
  · exact (Nat.pow_le_pow_left e _).trans (Nat.le_add_right _ _)
  · have h : k ≤ 2 * (k+1-m) := by omega
    have f := Nat.pow_le_pow_left h m
    rw [mul_pow] at f
    exact (f.trans (Nat.mul_le_mul_left _ (Nat.pow_sub_le_descFactorial k m))).trans
      (Nat.le_add_left _ _)

theorem ample (h m : ℕ) (hm : 2*m ≤ h) :
    h^m ≤ 2^m * h.descFactorial m := by
  have a : h ≤ 2*(h+1-m) := by omega
  have z := Nat.pow_le_pow_left a m
  rw [mul_pow] at z
  exact z.trans (Nat.mul_le_mul_left _ (Nat.pow_sub_le_descFactorial h m))

/-- The square sum of inverse loads uses a cap across different physical
rows. A fresh forward with that rate need not belong to the menu. -/
theorem pairs (f g d : I → ℝ) {L h : ℝ}
    (hf : ∀ i, f i ^ 2 ≤ f i + 2*L*d i)
    (hg : ∀ i, 0 ≤ g i ∧ g i ≤ h) :
    ∑ i, (f i + g i)^2 ≤
      2*∑ i, f i + 4*L*(∑ i, d i) + 2*h*(∑ i, g i) := by
  simp only [mul_sum, ← sum_add_distrib]
  apply sum_le_sum
  intro i _
  nlinarith only [hf i, sq_nonneg (f i-g i),
    mul_le_mul_of_nonneg_right (hg i).2 (hg i).1]

/- A row is the second input coordinate. true stands for a forward call.
none stops the run. Repeated pairs are answered from the local cache
before entering this interface. -/
variable {R : Type}

def view (F : Perm (R × I)) (A : I → Prop) (a b : I)
    (fw : Bool) (x : R × I) : Option (R × I) :=
  if fw then
    if x.2 = a then some (F (x.1,b))
    else if A x.2 then none else some (F x)
  else if A (F.symm x).2 then none else some (F.symm x)

def remap (F : Perm (R × I)) (p : Perm I) : Perm (R × I) :=
  ((Equiv.refl R).prodCongr p).trans F

omit [Fintype I] in
theorem inverseOutside (p : Perm I) (A : I → Prop) (fix : ∀ y, ¬ A y → p y = y)
    (y : I) (hy : ¬ A y) : p.symm y = y := by
  exact p.symm_apply_eq.mpr (fix y hy).symm

omit [Fintype I] in
theorem rowIdentity (F : Perm (R × I)) (p : Perm I) (A : I → Prop)
    (fix : ∀ y, ¬ A y → p y = y) (a : I) :
    view (remap F p) A a a = view F A a (p a) := by
  funext fw x
  rcases x with ⟨u,y⟩
  cases fw
  · change (if A (p.symm (F.symm (u,y)).2) then none else
        some ((F.symm (u,y)).1,p.symm (F.symm (u,y)).2)) =
      (if A (F.symm (u,y)).2 then none else some (F.symm (u,y)))
    by_cases h : A (F.symm (u,y)).2
    · have h' : A (p.symm (F.symm (u,y)).2) := by
        by_contra hh
        have he := fix _ hh
        rw [p.apply_symm_apply] at he
        exact hh (he ▸ h)
      simp [h, h']
    · rw [inverseOutside p A fix _ h]
  · by_cases e : y = a
    · subst y
      simp [view, remap]
    · by_cases h : A y
      · simp [view, e, h]
      · simp [view, remap, e, h, fix y h]

omit [Fintype I] in
theorem adaptive {Z : Type} (F : Perm (R × I)) (p : Perm I)
    (A : I → Prop) (fix : ∀ y, ¬ A y → p y = y) (a : I)
    (run : (Bool → R × I → Option (R × I)) → Z) :
    run (view (remap F p) A a a) = run (view F A a (p a)) :=
  congrArg run (rowIdentity F p A fix a)

#print axioms inverseOutside
#print axioms rowIdentity
#print axioms adaptive

#print axioms changeAt
#print axioms recover
#print axioms uniqueRecord
#print axioms diagonal
#print axioms ordinary
#print axioms ample
#print axioms pairs
end RowReplay
