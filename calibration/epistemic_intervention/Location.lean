import Audit
namespace Intervention.Location
/-! An input pulse traverses two possible coupling sites. A bypass pulse
enters between them. At most one site couples one pair. The registry can
report no coupling in either case, so the policies ignore it. -/

-- 0 = none, 1..6 upstream, 7..12 downstream in the original pair order.
abbrev Site := Fin 13
abbrev State := Site × Port
abbrev Action := Bool × Probe
abbrev Program := Policy Action Nat

def upstream (w : Link) : Site := ⟨w.val, by omega⟩
def downstream (w : Link) : Site := ⟨6+w.val, by omega⟩
def active (w : Site) (bypass : Bool) : Link :=
  if h : w.val ≤ 6 then (if bypass then 0 else ⟨w.val,by omega⟩)
  else ⟨w.val-6,by omega⟩
def response (w : State) (a : Action) :=
  accepts (active w.1 a.1,w.2) a.2
def locates (p : Program) := identifies response Prod.fst p

theorem active_up (w : Link) (b : Bool) :
    active (upstream w) b = if b then 0 else w := by
  simp [active,upstream, show w.val ≤ 6 by omega]

theorem active_down (w : Link) (h : w ≠ 0) (b : Bool) :
    active (downstream w) b = w := by
  have ne : w.val ≠ 0 := fun e => h (Fin.ext e)
  have z : ¬ 6+w.val ≤ 6 := by omega
  simp [active,downstream,z]
  apply Fin.ext; simp; omega

/-- Input-only pulses cannot locate the cause, even with unlimited rerouting. -/
theorem upstream_or_copy (p : Program)
    (input : ∀ f ∈ p, ∀ h, (f h).1 = false) : ¬ locates p := by
  have same (h : List Nat) :
      together response (upstream 1,0) (downstream 1,0) p h := by
    induction p generalizing h with
    | nil => trivial
    | cons f fs ih =>
      refine ⟨clean (f h).2 1,?_,?_,ih (fun g hg => input g (by simp [hg])) _⟩
      · simp [response,accepts,active_up,input f (by simp) h]
      · simp [response,accepts,active_down 1 (by decide)]
  intro ok
  exact (by decide : upstream 1 ≠ downstream 1) (ok _ _ (same []))

def rival (w : Link) (b : Bool) : Site := if b then downstream w else 0
def mark (w : Link) (b : Bool) (a : Action) :=
  if a.1 == b then spill a.2 w else none
def baseline (w : Link) (a : Action) :=
  clean a.2 (active (upstream w) a.1)

theorem rival_diff (w : Link) (hw : w ≠ 0) (b : Bool) : upstream w ≠ rival w b := by
  unfold upstream rival downstream
  have ne : w.val ≠ 0 := fun e => hw (Fin.ext e)
  split <;> intro h <;> have e := congrArg Fin.val h <;> simp at e <;> omega

theorem discrepancy (w : Link) (hw : w ≠ 0) (b : Bool) (a : Action) :
    baseline w a ^^^ clean a.2 (active (rival w b) a.1) =
      match mark w b a with
      | none => 0
      | some j => bit j := by
  obtain ⟨k,q⟩ := a
  have zeroSite (x : Bool) : active 0 x = 0 := by cases x <;> rfl
  cases k <;> cases b <;>
    simp [baseline,active_up,rival,active_down w hw,zeroSite,zero,mark] <;> rfl

theorem match_at (w : Link) (hw : w ≠ 0) (b : Bool) (a : Action) (j : Port)
    (c : ∀ i, mark w b a = some i → i=j) :
    response (rival w b,j) a (baseline w a) ∧
    response (upstream w,j) a (clean a.2 (active (rival w b) a.1)) := by
  have d := discrepancy w hw b a
  let x := baseline w a
  let y := clean a.2 (active (rival w b) a.1)
  change (x=y ∨ x=y ^^^ bit j) ∧ (y=x ∨ y=x ^^^ bit j)
  cases h : mark w b a with
  | none =>
    rw [h] at d
    change x ^^^ y = 0 at d
    have eq : x = y := by simpa [Nat.xor_assoc] using congrArg (fun n => n ^^^ y) d
    exact ⟨.inl eq,.inl eq.symm⟩
  | some i =>
    rw [h,c i h] at d
    change x ^^^ y = bit j at d
    rw [← d]
    constructor
    · right; rw [Nat.xor_comm x y, ← Nat.xor_assoc]; simp
    · right; rw [← Nat.xor_assoc]; simp

def run (w : Link) : Program → List Nat → List Action
  | [], _ => []
  | f::fs,h => f h :: run w fs (baseline w (f h)::h)

def marks (w : Link) (b : Bool) (qs : List Action) := qs.filterMap (mark w b)

theorem counts (w : Link) (p : Program) (h : List Nat) :
    (marks w true (run w p h)).length + (marks w false (run w p h)).length ≤ p.length := by
  induction p generalizing h with
  | nil => simp [run,marks]
  | cons f fs ih =>
    specialize ih (baseline w (f h)::h)
    simp only [run,List.length_cons,marks,List.filterMap_cons] at *
    cases b : (f h).1 <;> cases t : spill (f h).2 w <;>
      simp [mark,b,t] at * <;> omega

theorem spare (p : Program) (short : p.length ≤ 4) :
    ∃ w : Link, w ≠ 0 ∧ ∃ b : Bool, (marks w b (run w p [])).length ≤ 1 := by
  cases p with
  | nil => exact ⟨1,by decide,true,by decide⟩
  | cons f fs =>
    obtain ⟨w,diff,s⟩ := insufficient [(f []).2] 0 (by simp)
    have miss : spill (f []).2 w = none := by
      cases ht : spill (f []).2 w with
      | none => rfl
      | some r => simp [hits,ht] at s
    have bound := counts w fs [baseline w (f [])]
    have skip (b : Bool) : marks w b (run w (f::fs) []) =
        marks w b (run w fs [baseline w (f [])]) := by
      simp [run,marks,List.filterMap_cons,mark,miss]
    rw [List.length_cons] at short
    refine ⟨w,diff,?_⟩
    by_cases he : (marks w true (run w fs [baseline w (f [])])).length ≤ 1
    · exact ⟨true,by rw [skip]; exact he⟩
    · exact ⟨false,by rw [skip]; omega⟩

theorem mimic_prefix (w : Link) (hw : w ≠ 0) (b : Bool) (p : Program)
    (last : List Nat → Action) (h : List Nat) (g : Port)
    (cover : ∀ r ∈ marks w b (run w p h), r=g) :
    ∃ f, together response (upstream w,f) (rival w b,g) (p ++ [last]) h := by
  induction p generalizing h with
  | nil =>
    let f := (mark w b (last h)).getD 0
    have s := match_at w hw b (last h) f (fun i hi => by simp [f,hi])
    exact ⟨f,_,s.2,Or.inl rfl,trivial⟩
  | cons q qs ih =>
    rw [run] at cover
    obtain ⟨f,s⟩ := ih (baseline w (q h)::h) (by
      intro r hr
      obtain ⟨u,m,n⟩ := List.mem_filterMap.mp hr
      exact cover r (List.mem_filterMap.mpr ⟨u,by simp [m],n⟩))
    have ok := match_at w hw b (q h) g (fun i hi =>
      cover i (List.mem_filterMap.mpr ⟨q h,by simp,hi⟩))
    exact ⟨f,_,Or.inl rfl,ok.1,s⟩

theorem lower (p : Program) (ok : locates p) : 6 ≤ p.length := by
  apply Classical.byContradiction
  intro small
  cases h : p.reverse with
  | nil =>
    have empty : p=[] := by simpa using congrArg List.reverse h
    rw [empty] at ok
    exact (by decide : (0:Site) ≠ 1) (ok (0,0) (1,0) trivial)
  | cons last xs =>
    have endp : p=xs.reverse ++ [last] := by simpa using congrArg List.reverse h
    rw [endp] at ok small
    obtain ⟨w,d,b,n⟩ := spare xs.reverse (by simp at small ⊢; omega)
    have c : ∃ g, ∀ r ∈ marks w b (run w xs.reverse []), r = g := by
      cases he : marks w b (run w xs.reverse []) with
      | nil => exact ⟨0,by simp⟩
      | cons i is =>
        rw [he] at n
        have z : is=[] := by simpa using n
        exact ⟨i,by simp [z]⟩
    obtain ⟨g,m⟩ := c
    obtain ⟨f,t⟩ := mimic_prefix w d b xs.reverse last [] g m
    exact rival_diff w d b (ok _ _ t)

end Intervention.Location
