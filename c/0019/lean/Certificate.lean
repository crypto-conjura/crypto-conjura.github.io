/-!
A certificate for the most frequent answer of a randomized oracle machine.
The hypotheses are a finite input alphabet of cell addresses (a list),
finite uniform tapes, a query budget, replay of a trace on matching answers,
and a mode with error below one quarter for every table. No finiteness of
the value alphabet is needed. Repeated cells count once for a given tape.

Lean core only. This file does not formalize the asymptotic construction.
-/
set_option autoImplicit false
namespace Certificate
variable {I V R Y : Type}

def total (s : List I) (f : I → Nat) : Nat :=
  match s with
  | [] => 0
  | x :: t => f x + total t f

theorem add (s : List I) (f g : I → Nat) :
    total s (fun i => f i + g i) = total s f + total s g := by
  induction s with
  | nil => rfl
  | cons i t ih => simp only [total, ih]; omega

theorem swap (s : List I) (t : List R) (f : I → R → Nat) :
    total s (fun i => total t (f i)) = total t (fun r => total s (fun i => f i r)) := by
  induction s with
  | nil =>
    simp only [total]
    induction t with
    | nil => rfl
    | cons r t ih => rw [total, Nat.zero_add]; exact ih
  | cons i s ih =>
    simp only [total, ih]
    exact (add t (f i) (fun r => total s (fun j => f j r))).symm

theorem lower (s : List I) (f : I → Nat) (k c : Nat)
    (h : ∀ i ∈ s, k ≤ c * f i) : s.length*k ≤ c*total s f := by
  induction s with
  | nil => simp [total]
  | cons i t ih =>
    simp only [List.forall_mem_cons] at h
    rw [List.length_cons, Nat.add_mul, Nat.one_mul, total, Nat.mul_add]
    have := ih h.2
    omega

theorem upper (s : List I) (f : I → Nat) (k c : Nat)
    (h : ∀ i ∈ s, c * f i ≤ k) : c*total s f ≤ s.length*k := by
  induction s with
  | nil => simp [total]
  | cons i t ih =>
    simp only [List.forall_mem_cons] at h
    rw [List.length_cons, Nat.add_mul, Nat.one_mul, total, Nat.mul_add]
    have := ih h.2
    omega

theorem subset_sum (s : List I) (f : I → Nat) (p : I → Bool) :
    total (s.filter p) f ≤ total s f := by
  induction s with
  | nil => exact Nat.le_refl _
  | cons i t ih => cases h : p i <;> simp [h, total] <;> omega

theorem member (s : List I) (f : I → Nat) {i : I} (h : i ∈ s) :
    f i ≤ total s f := by
  induction s with
  | nil => contradiction
  | cons j t ih =>
    rw [total]
    rcases List.mem_cons.mp h with e | m
    · subst j; omega
    · have := ih m; omega

theorem single [DecidableEq I] (s : List I) {i : I}
    (nd : s.Nodup) (hi : i ∈ s) : s.filter (fun j => decide (j = i)) = [i] := by
  induction s with
  | nil => contradiction
  | cons j s ih =>
    obtain ⟨notin, tail⟩ := List.nodup_cons.mp nd
    by_cases e : j = i
    · subst j
      have empty : s.filter (fun j => decide (j = i)) = [] := by
        apply List.eq_nil_iff_forall_not_mem.mpr
        intro k hk
        obtain ⟨mem,p⟩ := List.mem_filter.mp hk
        have : k = i := of_decide_eq_true p
        exact notin (this ▸ mem)
      simp [empty]
    · have mem : i ∈ s := (List.mem_cons.mp hi).resolve_left (Ne.symm e)
      simp [e, ih tail mem]

theorem shorter [DecidableEq I] (s : List I) {i : I} (hi : i ∈ s) :
    (s.filter (fun j => decide (j ≠ i))).length < s.length := by
  induction s with
  | nil => contradiction
  | cons j s ih =>
    by_cases e : j = i
    · subst j
      have h := List.length_filter_le (fun j => decide (j ≠ i)) s
      simp only [List.filter_cons, ne_eq, not_true_eq_false, decide_false,
        Bool.false_eq_true, ↓reduceIte, List.length_cons]
      exact Nat.lt_succ_of_le h
    · have mem : i ∈ s := (List.mem_cons.mp hi).resolve_left (Ne.symm e)
      simpa [e] using ih mem

structure Machine (I V R Y : Type) where
  cells : List I
  distinct : cells.Nodup
  tapes : List R
  nonempty : 0 < tapes.length
  q : Nat
  reads : (I → V) → R → I → Bool
  output : (I → V) → R → Y
  mode : (I → V) → Y
  cost : ∀ a r, total cells (fun i => (reads a r i).toNat) ≤ q
  replay : ∀ a b r, (∀ i ∈ cells, reads a r i = true → a i = b i) →
    output a r = output b r

variable [DecidableEq I] [DecidableEq V] [DecidableEq Y]
variable (M : Machine I V R Y)

def freq (a : I → V) (i : I) : Nat :=
  total M.tapes fun r => (M.reads a r i).toNat

def misses (a : I → V) (r : R) : Nat :=
  if M.output a r = M.mode a then 0 else 1

def delta (a b : I → V) := M.cells.filter (fun i => decide (a i ≠ b i))

def heavy (a : I → V) := M.cells.filter (fun i =>
  decide (M.tapes.length ≤ (4*M.q)*freq M a i))

omit [DecidableEq I] [DecidableEq V] [DecidableEq Y] in
theorem budget (a : I → V) :
    total M.cells (freq M a) ≤ M.tapes.length * M.q := by
  unfold freq
  rw [swap]
  simpa using upper M.tapes
    (fun r => total M.cells (fun i => (M.reads a r i).toNat)) M.q 1
    (by simpa using fun r (_ : r ∈ M.tapes) => M.cost a r)

omit [DecidableEq I] [DecidableEq V] [DecidableEq Y] in
theorem small (a : I → V) : (heavy M a).length ≤ 4*M.q*M.q := by
  have h := lower (heavy M a) (freq M a) M.tapes.length (4*M.q)
    (fun i hi => of_decide_eq_true (List.mem_filter.mp hi).2)
  have u := Nat.mul_le_mul_left (4*M.q)
    (Nat.le_trans (subset_sum M.cells (freq M a)
      (fun i => decide (M.tapes.length ≤ (4*M.q)*freq M a i))) (budget M a))
  apply Nat.le_of_mul_le_mul_right _ M.nonempty
  exact Nat.le_trans h (Nat.le_trans u (Nat.le_of_eq (by ac_rfl)))

variable (good : ∀ a, 4 * total M.tapes (misses M a) < M.tapes.length)
omit [DecidableEq I] in
include good in
theorem separation (a b : I → V) (h : M.mode a ≠ M.mode b) :
    M.tapes.length < 2 * total (delta M a b) (freq M a) := by
  let hit := fun r => total (delta M a b) (fun i => (M.reads a r i).toNat)
  have t : ∀ r ∈ M.tapes, 1 ≤ 1 * ((misses M a r + misses M b r) + hit r) := by
    intro r _
    by_cases e : M.output a r = M.mode a
    · by_cases f : M.output b r = M.mode b
      · have ex : ∃ i ∈ delta M a b, M.reads a r i = true := by
          apply Classical.byContradiction
          intro hh
          apply h
          rw [← e, ← f]
          apply M.replay
          intro i hi hr
          apply Classical.byContradiction
          intro ne
          exact hh ⟨i, List.mem_filter.mpr ⟨hi, decide_eq_true ne⟩, hr⟩
        obtain ⟨i,hi,hr⟩ := ex
        have u := member (delta M a b) (fun j => (M.reads a r j).toNat) hi
        simp only [hr, Bool.toNat_true] at u
        unfold hit
        omega
      · simp [misses, f]; omega
    · simp [misses, e]; omega
  have low := lower M.tapes (fun r => (misses M a r + misses M b r) + hit r) 1 1 t
  rw [add, add] at low
  unfold freq
  rw [swap]
  unfold hit at low
  have ha := good a
  have hb := good b
  omega

include good in
theorem stable (a b : I → V) (keep : ∀ i ∈ heavy M a, a i = b i) :
    M.mode a = M.mode b := by
  suffices aux : ∀ n (c : I → V), (delta M a c).length ≤ n →
      (∀ i ∈ heavy M a, a i = c i) → M.mode a = M.mode c from
    aux _ b (Nat.le_refl _) keep
  intro n
  induction n using Nat.strongRecOn with
  | ind n ih =>
    intro c bound agree
    apply Classical.byContradiction
    intro change
    have costly : ∀ i ∈ delta M a c, M.tapes.length ≤ 2 * freq M c i := by
      intro i hi
      let d := fun j => if j = i then a i else c j
      have save : ∀ j ∈ heavy M a, a j = d j := by
        intro j hj
        by_cases e : j = i
        · simp [d, e]
        · simp [d, e, agree j hj]
      have less : (delta M a d).length < (delta M a c).length := by
        have eq : delta M a d = (delta M a c).filter (fun j => decide (j ≠ i)) := by
          unfold delta
          rw [List.filter_filter]
          apply List.filter_congr
          intro j _
          by_cases e : j = i <;> simp [d, e]
        rw [eq]
        exact shorter _ hi
      have same := ih _ (Nat.lt_of_lt_of_le less bound) d (Nat.le_refl _) save
      have diff : M.mode c ≠ M.mode d := fun e => change (same.trans e.symm)
      have sep := separation M good c d diff
      have one : delta M c d = [i] := by
        have hi' := List.mem_filter.mp hi
        have hne : a i ≠ c i := of_decide_eq_true hi'.2
        have eq : delta M c d = M.cells.filter (fun j => decide (j = i)) := by
          unfold delta
          apply List.filter_congr
          intro j _
          by_cases e : j = i <;> simp [d, e, Ne.symm hne]
        rw [eq]
        exact single _ M.distinct hi'.1
      rw [one] at sep
      simp [total] at sep
      omega
    have count : (delta M a c).length ≤ 2*M.q := by
      have l := lower _ _ _ _ costly
      have u := Nat.mul_le_mul_left 2 (Nat.le_trans
        (subset_sum M.cells (freq M c) (fun i => decide (a i ≠ c i))) (budget M c))
      apply Nat.le_of_mul_le_mul_right _ M.nonempty
      exact Nat.le_trans l (Nat.le_trans u (Nat.le_of_eq (by ac_rfl)))
    have light : ∀ i ∈ delta M a c, (4*M.q)*freq M a i ≤ M.tapes.length := by
      intro i hi
      have hi' := List.mem_filter.mp hi
      apply Classical.byContradiction
      intro e
      have hh : i ∈ heavy M a := List.mem_filter.mpr ⟨hi'.1, decide_eq_true (by omega)⟩
      exact (of_decide_eq_true hi'.2) (agree i hh)
    have hi := Nat.le_trans (upper _ _ _ _ light) (Nat.mul_le_mul_right _ count)
    have sep := separation M good a c change
    by_cases z : M.q = 0
    · have zero := Nat.le_trans (subset_sum M.cells (freq M a) (fun i => decide (a i ≠ c i))) (budget M a)
      change total (delta M a c) (freq M a) ≤ M.tapes.length * M.q at zero
      rw [z, Nat.mul_zero] at zero
      omega
    · have u := Nat.mul_lt_mul_of_pos_left sep (show 0 < 2*M.q by omega)
      have eq : 2*M.q * (2 * total (delta M a c) (freq M a)) =
          4*M.q * total (delta M a c) (freq M a) := by
        rw [← Nat.mul_assoc, Nat.mul_right_comm 2 M.q 2]
        <;> rfl
      omega

end Certificate
#print axioms Certificate.small
#print axioms Certificate.separation
#print axioms Certificate.stable
