import Std

namespace PolicyEvidence

-- c,t count successes on the shared pairs. u = T3, v = C4.
-- C3 and T4 are zero. Counts are ordered (control, treatment).
structure World where
  c : Nat
  t : Nat
  u : Bool
  v : Bool

abbrev Score := Nat × Nat
def assigned (w : World) : Score := (w.c + w.v.toNat, w.t + w.u.toNat)
def queue (w : World) : Score := (w.c + w.v.toNat, w.t)
def execution (w : World) : Score := (w.c, w.t + w.u.toNat)
def view (w : World) := (assigned w, queue w)

inductive Change where
  | reversal | tieChange | stable
  deriving DecidableEq, Repr

def classify (q e : Score) : Change :=
  if q.2 < q.1 ∧ e.1 < e.2 ∨ e.2 < e.1 ∧ q.1 < q.2 then .reversal
  else if (q.1 = q.2) ↔ (e.1 = e.2) then .stable else .tieChange

def label (w : World) := classify (queue w) (execution w)

-- For ANY number of shared pairs. No independence or sampling assumption.
theorem reversal_iff (w : World) :
    label w = .reversal ↔ w.c = w.t ∧ w.u = true ∧ w.v = true := by
  rcases w with ⟨c,t,u,v⟩
  cases u <;> cases v <;> simp [label, classify, queue, execution] <;>
    (try split) <;> (try simp_all) <;> omega

theorem collision_iff (w : World) :
    queue w = execution w ↔ w.u = false ∧ w.v = false := by
  rcases w with ⟨c,t,u,v⟩
  cases u <;> cases v <;> simp [queue, execution]

def restore (a : Score) (v : Bool) : Score := (a.1 - v.toNat, a.2)

theorem recover (w : World) : restore (assigned w) w.v = execution w := by
  simp [restore, assigned, execution]

theorem one_bit (w : World) :
    classify (view w).2 (restore (view w).1 w.v) = label w := by
  simp [view, recover, label]

-- The two witnesses are realizable on two shared pairs.
def left : World := ⟨2,1,true,false⟩
def right : World := ⟨1,1,true,true⟩
theorem witness : view left = view right ∧ label left = .tieChange ∧
    label right = .reversal := by decide

theorem no_decoder :
    ¬ ∃ f : Score × Score → Change, ∀ w : World, w.c ≤ 2 → w.t ≤ 2 →
      f (view w) = label w := by
  rintro ⟨f,h⟩
  have hl := h left (by decide) (by decide)
  have hr := h right (by decide) (by decide)
  rw [witness.1, witness.2.1, hr, witness.2.2] at hl
  contradiction

-- For n shared pairs, a new bit is needed precisely when both possible
-- values of C4 fit and they induce different labels.
def ambiguous (n : Nat) (s : Score × Score) : Prop :=
  0 < s.1.1 ∧ s.1.1 ≤ n ∧
  classify s.2 (restore s.1 false) ≠ classify s.2 (restore s.1 true)

instance (n : Nat) (s : Score × Score) : Decidable (ambiguous n s) := by
  unfold ambiguous
  infer_instance

theorem exact_query (n : Nat) (w : World) (hc : w.c ≤ n) (ht : w.t ≤ n) :
    ambiguous n (view w) ↔
      ∃ z : World, z.c ≤ n ∧ z.t ≤ n ∧ view z = view w ∧ label z ≠ label w := by
  constructor
  · rcases w with ⟨c,t,u,v⟩
    cases v
    · refine fun h => ⟨⟨c-1,t,u,true⟩, by change c-1 ≤ n; exact Nat.le_trans (Nat.sub_le ..) hc, ht, ?_, ?_⟩
      · simp [ambiguous, view, assigned] at h
        simp [view, queue, assigned, Nat.sub_add_cancel (show 1 ≤ c by omega)]
      · simp [ambiguous, view, assigned, restore, queue] at h
        simpa [label, queue, execution, Nat.sub_add_cancel (show 1 ≤ c by omega)]
          using Ne.symm h.2.2
    · intro h
      simp [ambiguous, view, assigned, restore, queue] at h
      exact ⟨⟨c+1,t,u,false⟩, h.1, ht, by simp [view, assigned, queue],
        by simpa [label, queue, execution] using h.2⟩
  · rintro ⟨z,hz,_,eq,ne⟩
    rw [← one_bit z, ← one_bit w, eq] at ne
    have same := congrArg (fun s : Score × Score => s.1.1) eq
    simp [view, assigned] at same
    unfold ambiguous
    cases hv : w.v <;> cases zv : z.v <;> simp [hv,zv] at ne same
    · exact ⟨by simp [view, assigned, hv]; omega, by simp [view, assigned, hv]; omega, Ne.symm ne⟩
    · exact ⟨by simp [view, assigned, hv], by simp [view, assigned, hv]; omega, ne⟩

-- An uncued reviewer need not know the timeout rules. For any two
-- single-pair deletions from one fixed ledger, each deleted contribution
-- is an integer in [-1,1]. Strict reversal forces the full margin to zero.
theorem arbitrary_deletions (margin x y : Int)
    (hx : -1 ≤ x ∧ x ≤ 1) (hy : -1 ≤ y ∧ y ≤ 1) :
    (margin - x < 0 ∧ 0 < margin - y) ↔
      (margin = 0 ∧ x = 1 ∧ y = -1) := by
  omega

def bits := [false, true]
def worlds : List World :=
  bits.flatMap fun a => bits.flatMap fun b =>
  bits.flatMap fun c => bits.flatMap fun d =>
  bits.flatMap fun u => bits.map fun v =>
    ⟨a.toNat + c.toNat, b.toNat + d.toNat, u, v⟩

set_option maxRecDepth 4096 in
set_option maxHeartbeats 2000000 in
theorem census :
    worlds.length = 64 ∧
    (worlds.filter fun w => label w == .reversal).length = 6 ∧
    (worlds.filter fun w => label w == .tieChange).length = 28 ∧
    (worlds.filter fun w => label w == .stable).length = 30 ∧
    (worlds.filter fun w => decide (ambiguous 2 (view w))).length = 30 ∧
    (worlds.map view).eraseDups.length = 24 ∧
    ((worlds.map view).eraseDups.filter fun s => decide (ambiguous 2 s)).length = 7 := by
  decide +kernel

#print axioms reversal_iff
#print axioms collision_iff
#print axioms no_decoder
#print axioms one_bit
#print axioms exact_query
#print axioms arbitrary_deletions
#print axioms census
end PolicyEvidence
