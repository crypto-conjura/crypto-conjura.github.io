import CircleInformation

namespace CircleCopyLeakage

open CircleInformation

variable {ι : Type*} [DecidableEq ι]
variable (h : Finset ι → ℝ)

/-- Re-dealing the share from its conditional law over the two anchors
converts the five-variable information deficit into secret leakage. -/
theorem leakage_identity (a b c d s t u : Finset ι)
    (marginal : cmi h u d t - cmi h u d (a ∪ t) =
      cmi h b d t - cmi h b d (a ∪ t))
    (copy : cmi h u (c ∪ s) (a ∪ d ∪ t) = 0) :
    cmi h u s (c ∪ t) =
      cmi h b d t - cmi h b d (a ∪ t) - cmi h d c t -
      cmi h a d (c ∪ s ∪ t) +
      cmi h d c (u ∪ t) + cmi h u s (c ∪ d ∪ t) +
      cmi h u (c ∪ s) (a ∪ t) + cmi h a d (c ∪ s ∪ u ∪ t) := by
  have identity :
      cmi h u s (c ∪ t) =
        cmi h u d t - cmi h u d (a ∪ t) - cmi h d c t -
        cmi h a d (c ∪ s ∪ t) +
        cmi h d c (u ∪ t) + cmi h u s (c ∪ d ∪ t) +
        cmi h u (c ∪ s) (a ∪ t) + cmi h a d (c ∪ s ∪ u ∪ t) -
        cmi h u (c ∪ s) (a ∪ d ∪ t) := by
    simp only [cmi, Finset.union_left_comm, Finset.union_comm]
    ring
  rw [marginal, copy, sub_zero] at identity
  exact identity

theorem leakage_bound (hh : IsShannon h) (a b c d s t u : Finset ι)
    (marginal : cmi h u d t - cmi h u d (a ∪ t) =
      cmi h b d t - cmi h b d (a ∪ t))
    (copy : cmi h u (c ∪ s) (a ∪ d ∪ t) = 0) :
    cmi h b d t - cmi h b d (a ∪ t) - cmi h d c t -
      cmi h a d (c ∪ s ∪ t) ≤ cmi h u s (c ∪ t) := by
  have h₁ := mutual_nonneg h hh d c (u ∪ t)
  have h₂ := mutual_nonneg h hh u s (c ∪ d ∪ t)
  have h₃ := mutual_nonneg h hh u (c ∪ s) (a ∪ t)
  have h₄ := mutual_nonneg h hh a d (c ∪ s ∪ u ∪ t)
  linarith [leakage_identity h a b c d s t u marginal copy]

#print axioms leakage_identity
#print axioms leakage_bound

end CircleCopyLeakage
