import Mathlib.Basic.Real.Basic
import Mathlib.Data.Finset.Card
import Mathlib.Tactic.Linarith

/-! Finite implications for consensus with partial directories.
The protocol note specifies which message deliveries imply these hypotheses. -/
namespace Directory

section Counts

/-- The target quota fits in the honest part of the local directory. -/
theorem quota (a r h x y : ℝ) (ha : 0 ≤ a) (hr : 0 ≤ r)
    (hx : a*h ≤ x) (hy : y ≤ r*h) : a*(x+y) ≤ (a+r)*x := by
  linarith [mul_le_mul_of_nonneg_left hx hr, mul_le_mul_of_nonneg_left hy ha]

/-- a = 1-e, z = 1-2e, r = γ/(1-γ). The local quotas intersect,
even when the common signer need not be honest. -/
theorem quorumGap (a z r h n m u i p q : ℝ)
    (ha : 0 < a) (hr : 0 < r) (hh : 0 < h)
    (margin : r*(1+r) ≤ a*z)
    (hu : u < (1+r)*h) (hi : z*h ≤ i)
    (count : n + m = u + i)
    (hp : a*n ≤ (a+r)*p) (hq : a*m ≤ (a+r)*q) : u < p+q := by
  have aux : r*u < a*i := by
    calc
      r*u < r*((1+r)*h) := mul_lt_mul_of_pos_left hu hr
      _ ≤ a*(z*h) := by linarith [mul_le_mul_of_nonneg_right margin hh.le]
      _ ≤ a*i := mul_le_mul_of_nonneg_left hi ha.le
  by_contra! hle
  linarith [congrArg (a * ·) count,
    mul_le_mul_of_nonneg_left hle (add_nonneg ha.le hr.le)]

theorem kingMargin (e r : ℝ) (he : 0 ≤ e) (he' : 2*e < 1)
    (hr : 0 < r) (h : r*(1+r) ≤ (1-e)*(1-2*e)) : r < 1-2*e := by
  nlinarith [mul_nonneg he (show 0 ≤ 1-2*e by linarith), sq_pos_of_pos hr]

theorem kingRelay (e r h x y heard : ℝ) (hh : 0 < h)
    (gap : r < 1-2*e) (hx : (1-e)*h ≤ x)
    (hy : y ≤ r*h) (hheard : x-e*h ≤ heard) : y < heard := by
  linarith [mul_lt_mul_of_pos_right gap hh]

/-- Joint local and global caps, with w bounding the extra
identities in any pair in units of h. -/
theorem mixedGap (a z r w h n m u i p q : ℝ)
    (ha : 0 < a) (hr : 0 ≤ r) (hh : 0 < h)
    (margin : r*(1+w) < a*z)
    (hu : u ≤ (1+w)*h) (hi : z*h ≤ i)
    (count : n + m = u + i)
    (hp : a*n ≤ (a+r)*p) (hq : a*m ≤ (a+r)*q) : u < p+q := by
  have aux : r*u < a*i := by
    calc
      r*u ≤ r*((1+w)*h) := mul_le_mul_of_nonneg_left hu hr
      _ < a*(z*h) := by linarith [mul_lt_mul_of_pos_right margin hh]
      _ ≤ a*i := mul_le_mul_of_nonneg_left hi ha.le
  by_contra! hle
  linarith [congrArg (a * ·) count,
    mul_le_mul_of_nonneg_left hle (add_nonneg ha.le hr)]

theorem pairExtra (x y u v w r h : ℝ)
    (hx : x ≤ r*h) (hy : y ≤ r*h) (hp : u ≤ h+x+y)
    (hg : u ≤ h+v*h) (hw : w = min v (2*r)) : u ≤ (1+w)*h := by
  rw [hw, add_mul, one_mul]
  by_cases h' : v ≤ 2*r
  · rw [min_eq_left h']
    exact hg
  · rw [min_eq_right (le_of_not_ge h')]
    linarith

theorem perList (r : ℝ) (hr : 0 ≤ r) :
    r*(1+2*r) < 1 ↔ r < 1/2 := by
  constructor
  · intro h
    by_contra! a
    nlinarith
  · intro h
    nlinarith [mul_lt_mul_of_pos_right h (show 0 < 1+r by linarith)]

/-- The two endpoint worlds may contain 1-2e extra identities
in units of the middle block size. -/
theorem endpoint (e s z r : ℝ) (he : 2*e ≤ 1)
    (split : z = e*(1+s+z)) (bound : (1-e)*(1-2*e) ≤ r*(1+s)) :
    1-2*e ≤ r*(1+s+z) := by
  have hh : 0 < 1-e := by linarith
  apply le_of_mul_le_mul_left _ hh
  linarith [congrArg (r * ·) split]

end Counts

section Sets
variable {K : Type} [DecidableEq K] {G J S T H : Finset K} {p q : ℕ}

/-- Every two local quorums meet. -/
theorem overlap (gap : (G ∪ J).card < p + q)
    (sg : S ⊆ G) (tj : T ⊆ J) (sp : p ≤ S.card) (tq : q ≤ T.card) :
    ∃ x, x ∈ S ∧ x ∈ T := by
  have h := Finset.card_le_card (Finset.union_subset_union sg tj)
  have e := Finset.card_union_add_card_inter S T
  obtain ⟨x, hx⟩ := Finset.card_pos.mp (show 0 < (S ∩ T).card by omega)
  exact ⟨x, (Finset.mem_inter.mp hx)⟩

/-- The relay only needs to preserve signers also known to the receiver. -/
theorem relay (gap : (G ∪ J).card < p + q)
    (sg : S ⊆ G) (sp : p ≤ S.card) (deliver : S ∩ J ⊆ T) :
    J.card < T.card + q := by
  have h := Finset.card_le_card (Finset.union_subset_union sg (Finset.Subset.refl J))
  have e := Finset.card_union_add_card_inter S J
  have t := Finset.card_le_card deliver
  omega

/-- A weak threshold always contains an honest signer. -/
theorem honestWitness (available : q ≤ (J ∩ H).card)
    (tj : T ⊆ J) (weak : J.card < T.card + q) :
    ∃ x, x ∈ T ∧ x ∈ H := by
  have h := Finset.card_le_card (Finset.union_subset tj (Finset.inter_subset_left (s₁ := J) (s₂ := H)))
  have e := Finset.card_union_add_card_inter T (J ∩ H)
  obtain ⟨x,hx⟩ := Finset.card_pos.mp (show 0 < (T ∩ (J ∩ H)).card by omega)
  exact ⟨x, (Finset.mem_inter.mp hx).1,
    (Finset.mem_inter.mp (Finset.mem_inter.mp hx).2).2⟩

/-- A clean direct set contains no signer for which an opposite packet
arrived directly or in a relay from the other honest observer. -/
theorem noOpposite (gap : (G ∪ J).card < p + q)
    (sg : S ⊆ G) (tj : T ⊆ J) (sp : p ≤ S.card) (tq : q ≤ T.card)
    (seen : Finset K) (deliver : S ∩ J ⊆ seen)
    (clean : ∀ x ∈ T, x ∉ seen) : False := by
  obtain ⟨x,hx,hy⟩ := overlap gap sg tj sp tq
  exact clean x hy (deliver (Finset.mem_inter.mpr ⟨hx,tj hy⟩))

end Sets

/-- The finite data at a phase. The flags below represent sets of identities.
All maps are total, but their values at non-honest receivers are irrelevant. -/
structure Phase (K : Type) where
  H : Finset K
  G : K → Finset K
  q : K → ℕ
  input : K → Bool
  votes : K → Bool → Finset K
  heard : K → Bool → Finset K
  direct : K → Bool → Finset K
  total : K → Bool → Finset K

namespace Phase
variable {K : Type} [DecidableEq K] (d : Phase K)

def pref (i : K) (b : Bool) : Prop := d.q i ≤ (d.votes i b).card
def weak (i : K) (b : Bool) : Prop := (d.G i).card < (d.total i b).card + d.q i
def lock (i : K) (b : Bool) : Prop := d.q i ≤ (d.direct i b).card

/-- Local contract. votes contains clean direct votes, heard also counts
second-round relays. direct and total are for preferences in rounds 3-4. -/
structure Legal : Prop where
  room : ∀ i ∈ d.H, d.q i ≤ (d.G i ∩ d.H).card
  gap : ∀ i ∈ d.H, ∀ j ∈ d.H, (d.G i ∪ d.G j).card < d.q i + d.q j
  known : ∀ i ∈ d.H, ∀ b, d.votes i b ⊆ d.G i
  clean : ∀ i ∈ d.H, ∀ b c, b ≠ c → ∀ x ∈ d.votes i b, x ∉ d.heard i c
  deliver : ∀ i ∈ d.H, ∀ j ∈ d.H, ∀ b, d.votes i b ∩ d.G j ⊆ d.heard j b
  honestVote : ∀ i ∈ d.H, ∀ x ∈ d.G i ∩ d.H, x ∈ d.votes i (d.input x)
  directKnown : ∀ i ∈ d.H, ∀ b, d.direct i b ⊆ d.G i
  totalKnown : ∀ i ∈ d.H, ∀ b, d.total i b ⊆ d.G i
  forward : ∀ i ∈ d.H, ∀ j ∈ d.H, ∀ b, d.direct i b ∩ d.G j ⊆ d.total j b
  authentic : ∀ i ∈ d.H, ∀ b, ∀ x ∈ d.total i b, x ∈ d.H → d.pref x b
  honestPref : ∀ i ∈ d.H, ∀ x ∈ d.G i ∩ d.H, ∀ b, d.pref x b → x ∈ d.direct i b

variable {d} (ok : d.Legal)
include ok

theorem uniquePref {i j : K} {b c : Bool} (hi : i ∈ d.H) (hj : j ∈ d.H)
    (p : d.pref i b) (q : d.pref j c) : b = c := by
  by_contra h
  exact noOpposite (ok.gap i hi j hj) (ok.known i hi b) (ok.known j hj c)
    p q _ (ok.deliver i hi j hj b) (ok.clean j hj c b (Ne.symm h))

theorem uniqueWeak {i j : K} {b c : Bool} (hi : i ∈ d.H) (hj : j ∈ d.H)
    (p : d.weak i b) (q : d.weak j c) : b = c := by
  obtain ⟨x,hx,h⟩ := honestWitness (ok.room i hi) (ok.totalKnown i hi b) p
  obtain ⟨y,hy,k⟩ := honestWitness (ok.room j hj) (ok.totalKnown j hj c) q
  exact uniquePref ok h k (ok.authentic i hi b x hx h) (ok.authentic j hj c y hy k)

theorem propagate {i j : K} {b : Bool} (hi : i ∈ d.H) (hj : j ∈ d.H)
    (p : d.lock i b) : d.weak j b :=
  relay (ok.gap i hi j hj) (ok.directKnown i hi b) p (ok.forward i hi j hj b)

theorem unanimous {b : Bool} (same : ∀ x ∈ d.H, d.input x = b)
    {i : K} (hi : i ∈ d.H) : d.lock i b := by
  apply (ok.room i hi).trans
  apply Finset.card_le_card
  intro x hx
  have h := (Finset.mem_inter.mp hx).2
  apply ok.honestPref i hi x hx b
  apply (ok.room x h).trans
  apply Finset.card_le_card
  intro y hy
  rw [← same y (Finset.mem_inter.mp hy).2]
  exact ok.honestVote x h y hy

/-- A follower uses the relayed king bit unless locked. -/
theorem preserve {b : Bool} (same : ∀ x ∈ d.H, d.input x = b)
    (out : K → Bool) (hold : ∀ i ∈ d.H, ∀ v, d.lock i v → out i = v) :
    ∀ i ∈ d.H, out i = b :=
  fun i hi => hold i hi b (unanimous ok same hi)

theorem align {king : K} (hk : king ∈ d.H) (v : Bool)
    (kingRule : ∀ b, d.weak king b → v = b)
    (out : K → Bool)
    (hold : ∀ i ∈ d.H, ∀ b, d.lock i b → out i = b)
    (follow : ∀ i ∈ d.H, (∀ b, ¬d.lock i b) → out i = v) :
    ∀ i ∈ d.H, out i = v := by
  intro i hi
  by_cases hh : ∃ b, d.lock i b
  · obtain ⟨b,hb⟩ := hh
    exact (hold i hi b hb).trans (kingRule b (propagate ok hi hk hb)).symm
  · exact follow i hi (fun b hb => hh ⟨b,hb⟩)
end Phase

theorem threeWorlds (p q r : ℝ) (bad : 1 ≤ p + q + r) :
    1 ≤ 3*p ∨ 1 ≤ 3*q ∨ 1 ≤ 3*r := by
  by_contra! h
  rcases h with ⟨h₁,h₂,h₃⟩
  linarith

#print axioms quota
#print axioms quorumGap
#print axioms kingMargin
#print axioms kingRelay
#print axioms mixedGap
#print axioms pairExtra
#print axioms perList
#print axioms endpoint
#print axioms overlap
#print axioms relay
#print axioms honestWitness
#print axioms noOpposite
#print axioms Phase.uniquePref
#print axioms Phase.uniqueWeak
#print axioms Phase.propagate
#print axioms Phase.unanimous
#print axioms Phase.preserve
#print axioms Phase.align
#print axioms threeWorlds
end Directory
