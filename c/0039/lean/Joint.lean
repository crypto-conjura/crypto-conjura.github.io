import Mathlib.Analysis.CStarAlgebra.ContinuousFunctionalCalculus.Order
import Mathlib.Analysis.CStarAlgebra.ContinuousFunctionalCalculus.Instances
import Mathlib.Tactic.LinearCombination
import Mathlib.Tactic.NoncommRing
import Mathlib.Tactic.Linarith
import Mathlib.Tactic.Positivity
import Mathlib.Tactic.FieldSimp

/-!
Joint binary decoding. A certificate on the real interval gives four
positive effects summing to the identity, each above its affine target,
in a unital C-star algebra. The application to states, the circuit
implementation and the optimality examples are on paper.
-/
noncomputable section
namespace Joint
def c : ℝ := Real.sqrt 2 - 1
def u : ℝ := Real.sqrt 2 / 2
def K : ℝ := 1 + u
def D : ℝ := 1 + 3*c

def F (x : ℝ) := c * x^2 * (x+u)^2 * (1+x) * (Real.sqrt 2-x)
def W (t : ℝ) := t + c*t*(1-t)*(2*t-1)
def R (x : ℝ) := Real.sqrt 2 + 2*x + Real.sqrt 2*x^2 + c*x^3
def H (x : ℝ) := (x+c+(1-c)*F (-x))/D
def L (x : ℝ) := (1+x)/4

private lemma root : Real.sqrt 2 ^ 2 = 2 := Real.sq_sqrt (by norm_num)
private lemma one_lt : 1 < Real.sqrt 2 := by
  nlinarith [root, Real.sqrt_nonneg 2]
private lemma lt_two : Real.sqrt 2 < 2 := by nlinarith [root]
private lemma posD : 0 < D := by unfold D c; linarith [one_lt]

theorem pair (x : ℝ) : F x + F (-x) = W (x^2) := by
  unfold F W c u
  have h := root
  grind +ring

theorem remainder (x : ℝ) :
    F x - (K*x-u) = (1-x)*(x-u)^2*R x := by
  unfold F R K c u
  have h := root
  grind +ring

theorem cubic (x : ℝ) (hx : -1 ≤ x) : 0 ≤ R x := by
  have hc : 0 ≤ c := by unfold c; linarith [one_lt]
  have hu : 0 ≤ u-c := by unfold c u; linarith [lt_two]
  have he : R x = (u-c) + Real.sqrt 2 * (x+u)^2 +
      c*(1+x)*((x-1/2)^2 + 3/4) := by
    unfold R u c
    have h := root
    grind +ring
  rw [he]
  have : 0 ≤ 1+x := by linarith
  positivity

theorem positiveF (x : ℝ) (lo : -1 ≤ x) (hi : x ≤ 1) : 0 ≤ F x := by
  have : 0 ≤ 1+x := by linarith
  have : 0 ≤ Real.sqrt 2 - x := by linarith [one_lt]
  have : 0 ≤ c := by unfold c; linarith [one_lt]
  unfold F
  positivity

theorem high (x : ℝ) (lo : -1 ≤ x) (hi : x ≤ 1) : K*x-u ≤ F x := by
  apply sub_nonneg.mp
  rw [remainder]
  exact mul_nonneg (mul_nonneg (sub_nonneg.mpr hi) (sq_nonneg _)) (cubic x lo)

structure Certificate (f g : ℝ → ℝ) (m b : ℝ) : Prop where
  cf : Continuous f
  cg : Continuous g
  evenPart : ∀ x, f x + f (-x) = g (x^2)
  norm : ∀ x, g x + g (1-x) = 1
  pos : ∀ x, -1 ≤ x → x ≤ 1 → 0 ≤ f x
  line : ∀ x, -1 ≤ x → x ≤ 1 → m*x+b ≤ f x

theorem strong : Certificate F W K (-u) := by
  refine ⟨by unfold F; fun_prop, by unfold W; fun_prop, pair, ?_, positiveF, ?_⟩
  · intro x; unfold W; ring
  · intro x h h'; exact high x h h'

theorem middle : Certificate H (fun t => (2*c + (1-c)*W t)/D) (1/D) (c/D) := by
  have hd := posD
  refine ⟨by unfold H F; fun_prop (disch := positivity),
    by unfold W; fun_prop (disch := positivity), ?_, ?_, ?_, ?_⟩
  · intro x
    unfold H
    rw [neg_neg, ← pair]
    ring
  · intro t
    field_simp
    unfold W D
    ring
  · intro x lo hi
    have hb := high (-x) (by linarith) (by linarith)
    have hc : 0 ≤ 1-c := by unfold c; linarith [lt_two]
    have he : x+c+(1-c)*(K*(-x)-u) = 0 := by
      unfold K u c
      have h := root
      grind +ring
    exact div_nonneg (by linarith [mul_le_mul_of_nonneg_left hb hc]) hd.le
  · intro x lo hi
    have hc : 0 ≤ 1-c := by unfold c; linarith [lt_two]
    have hb := mul_nonneg hc (positiveF (-x) (by linarith) (by linarith))
    unfold H
    field_simp
    linarith

theorem weak : Certificate L (fun _ => 1/2) (1/4) (1/4) := by
  refine ⟨by unfold L; fun_prop, continuous_const, ?_, ?_, ?_, ?_⟩
  · intro x; unfold L; ring
  · intro t; norm_num
  · intro x h _; unfold L; linarith
  · intro x _ _; unfold L; exact le_of_eq (by ring)
section Operators
variable {A : Type} [CStarAlgebra A]
variable {f g : ℝ → ℝ} {m b : ℝ}

theorem pair_sum (C : Certificate f g m b) (X : A) (hx : IsSelfAdjoint X) :
    cfc f X + cfc f (-X) = cfc g (X^2) := by
  rw [← cfc_comp_neg f X C.cf.continuousOn hx,
      ← cfc_add X f (fun r => f (-r)) C.cf.continuousOn
        (C.cf.comp continuous_neg).continuousOn]
  have he : (fun r => f r + f (-r)) = g ∘ (fun r : ℝ => r^2) := funext C.evenPart
  rw [he, cfc_comp g (fun r : ℝ => r^2) X hx C.cg.continuousOn,
      cfc_pow_id X 2 hx]

theorem complete (C : Certificate f g m b) (X Y : A)
    (hx : IsSelfAdjoint X) (hy : IsSelfAdjoint Y) (hs : X^2 + Y^2 = 1) :
    (cfc f X + cfc f (-X)) + (cfc f Y + cfc f (-Y)) = 1 := by
  rw [pair_sum C X hx, pair_sum C Y hy]
  have hv : cfc (fun r : ℝ => 1-r) (X^2) = Y^2 := by
    rw [cfc_sub (fun _ : ℝ => 1) (fun r => r) (X^2), cfc_const_one ℝ (X^2) (hx.pow 2),
      cfc_id' ℝ (X^2) (hx.pow 2)]
    exact sub_eq_of_eq_add' hs.symm
  rw [← hv, ← cfc_comp g (fun r : ℝ => 1-r) (X^2) (hx.pow 2) C.cg.continuousOn,
      ← cfc_add (X^2) g (g ∘ fun r => 1-r) C.cg.continuousOn
        (C.cg.comp (continuous_const.sub continuous_id)).continuousOn]
  have he : (fun r => g r + (g ∘ fun t => 1-t) r) = (fun _ : ℝ => 1) := funext C.norm
  rw [he, cfc_const_one ℝ (X^2) (hx.pow 2)]

theorem bounds [PartialOrder A] [StarOrderedRing A] [Nontrivial A] (C : Certificate f g m b) (X : A)
    (hx : IsSelfAdjoint X) (hn : ‖X‖ ≤ 1) :
    0 ≤ cfc f X ∧ m • X + algebraMap ℝ A b ≤ cfc f X := by
  have hs (r : ℝ) (hr : r ∈ spectrum ℝ X) : -1 ≤ r ∧ r ≤ 1 := by
    have ht := (spectrum.norm_le_norm_of_mem hr).trans hn
    rw [Real.norm_eq_abs] at ht
    exact abs_le.mp ht
  refine ⟨cfc_nonneg (fun r hr => C.pos r (hs r hr).1 (hs r hr).2), ?_⟩
  have ht : cfc (fun r => m*r + b) X ≤ cfc f X := by
    apply (cfc_le_iff _ _ X (by fun_prop) C.cf.continuousOn hx).mpr
    exact fun r hr => C.line r (hs r hr).1 (hs r hr).2
  rw [cfc_add X (fun r : ℝ => m*r) (fun _ => b),
      cfc_const_mul m (fun r : ℝ => r) X, cfc_id' ℝ X hx, cfc_const b X hx] at ht
  exact ht

def average (a b : A) := (1/2 : ℝ) • (a+b)

theorem combine (a b : A) (ha : a^2 = 1) (hb : b^2 = 1) :
    (average a b)^2 + (average a (-b))^2 = 1 := by
  unfold average
  rw [smul_pow, smul_pow, ← smul_add]
  have he : (a+b)^2 + (a + -b)^2 = a^2 + a^2 + (b^2 + b^2) := by noncomm_ring
  rw [he, ha, hb]
  module

theorem avg_norm (a b : A) (ha : ‖a‖ ≤ 1) (hb : ‖b‖ ≤ 1) :
    ‖average a b‖ ≤ 1 := by
  unfold average
  rw [norm_smul, Real.norm_eq_abs, abs_of_pos (by norm_num : (0:ℝ) < 1/2)]
  linarith [norm_add_le a b]

theorem reflect_norm [Nontrivial A] (a : A) (ha : IsSelfAdjoint a) (hs : a^2 = 1) : ‖a‖ ≤ 1 := by
  have he := CStarRing.norm_star_mul_self (x := a)
  rw [ha.star_eq, ← sq, hs, norm_one] at he
  nlinarith


variable [PartialOrder A]

def Certified (f : ℝ → ℝ) (m b : ℝ) (X Y : A) : Prop :=
  (cfc f X + cfc f (-X)) + (cfc f Y + cfc f (-Y)) = 1 ∧
  ∀ z ∈ [X, -X, Y, -Y], 0 ≤ cfc f z ∧ m • z + algebraMap ℝ A b ≤ cfc f z

/-- One four-outcome measurement for any two reflections. -/
theorem povm [StarOrderedRing A] [Nontrivial A] (C : Certificate f g m b) (a d : A)
    (ha : IsSelfAdjoint a) (hd : IsSelfAdjoint d) (sa : a^2 = 1) (sd : d^2 = 1) :
    Certified f m b (average a d) (average a (-d)) := by
  have hr : IsSelfAdjoint (1/2 : ℝ) := by simp [IsSelfAdjoint]
  have hx := hr.smul (ha.add hd)
  have hy := hr.smul (ha.add hd.neg)
  have na := reflect_norm a ha sa
  have nd := reflect_norm d hd sd
  have nx := avg_norm a d na nd
  have ny := avg_norm a (-d) na (by simpa)
  refine ⟨complete C _ _ hx hy (combine a d sa sd), ?_⟩
  intro z hz
  simp only [List.mem_cons, List.not_mem_nil, or_false] at hz
  rcases hz with rfl | rfl | rfl | rfl
  · exact bounds C _ hx nx
  · exact bounds C _ hx.neg (by rwa [norm_neg])
  · exact bounds C _ hy ny
  · exact bounds C _ hy.neg (by rwa [norm_neg])

/-- A positive, normalized, real-linear state on the common space.
The true label selects one of X, -X, Y, -Y. -/
theorem readout {X Y : A} (C : Certified f m b X Y)
    (ω : A →ₗ[ℝ] ℝ) (pos : Monotone ω) (hon : ω 1 = 1)
    (z : A) (hz : z ∈ [X, -X, Y, -Y]) : m*ω z + b ≤ ω (cfc f z) := by
  have h := pos (C.2 z hz).2
  rwa [map_add, Algebra.algebraMap_eq_smul_one, map_smul, map_smul,
    hon, smul_eq_mul, smul_eq_mul, mul_one] at h

end Operators

/-- p and q are the errors of the two bit decoders. -/
theorem threshold (p q e : ℝ) (hp : p ≤ e) (hq : q ≤ e)
    (he : e < (1-u)/2) : 1/2 < K*(1-p-q)-u := by
  have hk : 0 < K := by unfold K u; positivity
  have hu : K*u-u = 1/2 := by unfold K u; have h := root; grind +ring
  linarith [mul_lt_mul_of_pos_left (show u < 1-p-q by linarith) hk]

end Joint
#print axioms Joint.strong
#print axioms Joint.middle
#print axioms Joint.weak
#print axioms Joint.povm
#print axioms Joint.readout
#print axioms Joint.threshold

namespace Quorum


/-- n = 5t, f = 2/5, initial control 2t, request t, quorum 3t. -/
theorem counts (t : ℕ) (ht : 0 < t) :
    t + 1 ≤ 2*t ∧ 2*t + t > 2*t ∧ 2*t + t = 5*t - 2*t ∧
      2*t + t ≤ 5*t := by omega

/-- The maximum size after one nonempty phase is 2b - 1.
If the correctness threshold is n - b, this reaches it exactly
in the range n < 3b (under the minority assumption). -/
theorem onePhase (n b : ℕ) (minority : 2*b < n) :
    (∃ start more : ℕ, start ≤ b ∧ 1 ≤ more ∧ more + 1 ≤ b ∧
      start + more ≤ n ∧ n - b ≤ start + more) ↔ n < 3*b := by
  constructor
  · rintro ⟨start, more, a, e, c, d, f⟩
    omega
  · intro h
    exact ⟨b, b - 1, by omega⟩

theorem cumulative (n b start more : ℕ) (minority : 2*b < n)
    (cap : start + more ≤ b) : start + more < n - b := by omega

/-- With r batches the cap is b + r*(b-1), until all n are used.
Here we model sets by their cardinalities, allowing empty batches. -/
def Possible (b : ℕ) : ℕ → ℕ → Prop
  | 0, total => total ≤ b
  | r+1, total => ∃ old extra, Possible b r old ∧ extra+1 ≤ b ∧ total = old+extra

theorem capacity (b r total : ℕ) (h : 1 ≤ b) :
    Possible b r total ↔ total ≤ b+r*(b-1) := by
  induction r generalizing total with
  | zero => simp [Possible]
  | succ r ih =>
    rw [Possible, Nat.succ_mul]
    constructor
    · rintro ⟨old, extra, prev, lim, rfl⟩
      have := (ih old).mp prev
      omega
    · intro cap
      refine ⟨total - (b-1), min total (b-1), (ih _).mpr ?_, ?_, ?_⟩ <;> omega

theorem reaches (n b r : ℕ) (h : 1 ≤ b) (minority : 2*b < n) :
    (∃ total, Possible b r total ∧ total ≤ n ∧ n-b ≤ total) ↔ n-2*b ≤ r*(b-1) := by
  constructor
  · rintro ⟨total, prev, _, ht⟩
    have := (capacity b r total h).mp prev
    omega
  · intro hq
    refine ⟨n-b, (capacity b r _ h).mpr ?_, by omega, by omega⟩
    omega

end Quorum
#print axioms Quorum.counts
#print axioms Quorum.onePhase
#print axioms Quorum.cumulative
#print axioms Quorum.capacity
#print axioms Quorum.reaches
