import Mathlib.Basic.Real.Basic
import Mathlib.Tactic.Positivity
import Mathlib.Analysis.Convex.Jensen
import Mathlib.Analysis.Convex.Mul
import Mathlib.Tactic.Ring

/-!
Restriction moments for c/0011. We prove the deterministic approximation
inequality for arbitrary finite distributions within each row class.
The probabilistic upper bound, tree compression and asymptotics are on paper.
-/
noncomputable section
namespace Restriction
open Finset

variable {U X Z : Type} [Fintype U] [Fintype X] [Fintype Z]

def avg (w f : U → ℝ) := ∑ i, w i * f i

structure Law (w : U → ℝ) : Prop where
  nonneg : ∀ i, 0 ≤ w i
  total : ∑ i, w i = 1

lemma avg_even {w : U → ℝ} (hw : Law w) (f : U → ℝ) {k : ℕ} (hk : Even k) :
    (avg w f)^k ≤ avg w (fun i => (f i)^k) := by
  simpa only [avg, smul_eq_mul] using
    (hk.convexOn_pow (𝕜 := ℝ)).map_sum_le (p := f)
      (fun i _ => hw.nonneg i) hw.total (fun _ _ => Set.mem_univ _)

lemma exchange (w : U → ℝ) (m : X → ℝ) (f : U → X → ℝ) :
    avg w (fun i => avg m (f i)) = avg m (fun x => avg w (fun i => f i x)) := by
  simp only [avg, Finset.mul_sum]
  rw [Finset.sum_comm]
  exact sum_congr rfl fun _ _ => sum_congr rfl fun _ _ => mul_left_comm _ _ _

def innerRow (m : X → ℝ) (f g : X → ℝ) := avg m (fun x => f x * g x)

def corr (w : U → ℝ) (m : X → ℝ) (f : U → X → ℝ) (g : X → ℝ) :=
  avg w (fun i => innerRow m (f i) g)

def moment (w v : U → ℝ) (m : X → ℝ) (f : U → X → ℝ) (k : ℕ) :=
  avg w (fun i => avg v (fun j => (innerRow m (f i) (f j))^k))

lemma row_square (w : U → ℝ) {m : X → ℝ} (hm : Law m)
    (f : U → X → ℝ) (g : X → ℝ) (hg : ∀ x, g x ^ 2 = 1) :
    (corr w m f g)^2 ≤ avg w (fun i => avg w (fun j => innerRow m (f i) (f j))) := by
  unfold corr innerRow
  rw [exchange w m (fun i x => f i x * g x)]
  refine (avg_even hm _ (even_two)).trans_eq ?_
  have eqn (i : U) := exchange w m (fun j x => f i x * f j x)
  simp_rw [eqn]
  rw [exchange w m (fun i x => avg w (fun j => f i x * f j x))]
  unfold avg
  refine sum_congr rfl fun x _ => congrArg (fun t => m x * t) ?_
  simp only [← mul_assoc, ← Finset.sum_mul]
  rw [mul_pow, hg, mul_one, sq, Finset.sum_mul_sum]
  refine sum_congr rfl fun i _ => ?_
  rw [Finset.mul_sum]
  exact sum_congr rfl fun j _ => by ring

lemma class_bound {w : U → ℝ} (hw : Law w) {m : X → ℝ} (hm : Law m)
    (f : U → X → ℝ) (g : X → ℝ) (hg : ∀ x, g x ^ 2 = 1)
    {k : ℕ} (hk : Even k) :
    ((corr w m f g)^k)^2 ≤ moment w w m f k := by
  rw [← pow_mul, Nat.mul_comm, pow_mul]
  refine (pow_le_pow_left₀ (sq_nonneg _) (row_square w hm f g hg) k).trans ?_
  refine (avg_even hw _ hk).trans ?_
  exact sum_le_sum fun i _ => mul_le_mul_of_nonneg_left
    (avg_even hw (fun j => innerRow m (f i) (f j)) hk) (hw.nonneg i)

/-- A mixture indexed by R labels. The two draws in the full moment
are independent, including their labels. Take k = 2d in the note. -/
theorem restriction_bound {p : Z → ℝ} (hp : Law p) {w : Z → U → ℝ}
    (hw : ∀ z, Law (w z)) {m : X → ℝ} (hm : Law m) (f : U → X → ℝ)
    (g : Z → X → ℝ) (hg : ∀ z x, g z x ^ 2 = 1) {k : ℕ} (hk : Even k) :
    (avg p (fun z => corr (w z) m f (g z)))^(2*k) ≤
      (Fintype.card Z : ℝ) * avg p (fun z => avg p (fun y => moment (w z) (w y) m f k)) := by
  classical
  let h := fun z => corr (w z) m f (g z)
  rw [Nat.mul_comm, pow_mul]
  refine (pow_le_pow_left₀ (hk.pow_nonneg _) (avg_even hp h hk) 2).trans ?_
  have cs := sum_mul_sq_le_sq_mul_sq univ (fun _ : Z => (1 : ℝ))
    (fun z => p z * (h z)^k)
  simp only [one_pow, one_mul, sum_const, card_univ, nsmul_eq_mul, mul_one] at cs
  refine cs.trans (mul_le_mul_of_nonneg_left (sum_le_sum fun z _ => ?_) (by positivity))
  rw [mul_pow, sq (p z), mul_assoc]
  refine mul_le_mul_of_nonneg_left ?_ (hp.nonneg z)
  refine (mul_le_mul_of_nonneg_left (class_bound (hw z) hm f (g z) (hg z) hk)
    (hp.nonneg z)).trans ?_
  refine single_le_sum (f := fun y => p y * moment (w z) (w y) m f k) ?_ (mem_univ z)
  exact fun y _ => mul_nonneg (hp.nonneg y) (sum_nonneg fun i _ =>
    mul_nonneg ((hw z).nonneg i) (sum_nonneg fun j _ =>
      mul_nonneg ((hw y).nonneg j) (hk.pow_nonneg _)))

#print axioms row_square
#print axioms class_bound
#print axioms restriction_bound
end Restriction
