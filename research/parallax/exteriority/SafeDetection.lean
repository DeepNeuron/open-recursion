import Std

/-!
# PARALLAX — The Geometry of Epistemic Exteriority

Safe detection with one baseline. Deep Prasad's "Effective Sovereignty" and
"Covert Agreements and the Coming Sovereignty Shift" motivate the question.
Lean 4.19.0, standard library only. Check with lean SafeDetection.lean.

An institution claims one deterministic response profile. Normalize each
answer to false for agreement with the profile and true for a discrepancy.
The auditor has an external family of possible departures W. The detector
never receives a world label. It only gets answers to the probes it selects.

Keeping an exit must hold even for the probe that reveals a discrepancy.
Safety is supplied as a predicate. It may not be inferred from a reassuring
answer. Here safety is stable and composes across steps. History-dependent
harms, noisy answers and multiple baseline profiles require other models.
This is a theorem about a declared challenge family. It cannot certify
that the family exhausts reality or identify an actor behind a discrepancy.
-/

namespace Exteriority
variable {W P : Type}

structure Audit (W P : Type) where
  differs : W → P → Bool
  keepsExit : Option W → P → Prop

-- none is the declared baseline, some w is a departure.
inductive Tree (P : Type) where
  | stop (alarm : Bool)
  | ask (p : P) (same changed : Tree P)

def run (a : Audit W P) (w : Option W) : Tree P → Bool
  | .stop b => b
  | .ask p l r => match w with
    | none => run a none l
    | some x => if a.differs x p then run a w r else run a w l

def safe (a : Audit W P) (w : Option W) : Tree P → Prop
  | .stop _ => True
  | .ask p l r => a.keepsExit w p ∧ match w with
    | none => safe a none l
    | some x => if a.differs x p then safe a w r else safe a w l

def Correct (a : Audit W P) (live : W → Prop) (t : Tree P) : Prop :=
  (safe a none t ∧ run a none t = false) ∧
  ∀ x, live x → safe a (some x) t ∧ run a (some x) t = true

-- A list covers the remaining departures if each probe preserves exit
-- in all still possible worlds, and every departure eventually disagrees.
def Cover (a : Audit W P) (live : W → Prop) : List P → Prop
  | [] => ∀ x, ¬ live x
  | p :: ps => a.keepsExit none p ∧
      (∀ x, live x → a.keepsExit (some x) p) ∧
      Cover a (fun x => live x ∧ a.differs x p = false) ps

def spine : Tree P → List P
  | .stop _ => []
  | .ask p l _ => p :: spine l

def checkList : List P → Tree P
  | [] => .stop false
  | p :: ps => .ask p (checkList ps) (.stop true)

variable {a : Audit W P} {live : W → Prop}

theorem necessary {t : Tree P} (h : Correct a live t) :
    Cover a live (spine t) := by
  induction t generalizing live with
  | stop b =>
    intro x hx
    have hb : b = false := h.1.2
    have hc : b = true := (h.2 x hx).2
    exact Bool.false_ne_true (hb.symm.trans hc)
  | ask p l r ih _ =>
    rcases h with ⟨⟨hs, hr⟩, hx⟩
    simp only [safe, run] at hs hr hx
    refine ⟨hs.1, fun x h => (hx x h).1.1, ih ⟨⟨hs.2, hr⟩, ?_⟩⟩
    rintro x ⟨h, same⟩
    have H := hx x h
    simp [same] at H
    exact ⟨H.1.2, H.2⟩

theorem sufficient {ps : List P} (h : Cover a live ps) :
    Correct a live (checkList ps) := by
  induction ps generalizing live with
  | nil => exact ⟨⟨trivial, rfl⟩, fun x hx => (h x hx).elim⟩
  | cons p ps ih =>
    simp only [Cover] at h
    have k := ih h.2.2
    refine ⟨⟨⟨h.1, k.1.1⟩, k.1.2⟩, ?_⟩
    intro x hx
    have ok := h.2.1 x hx
    cases e : a.differs x p with
    | false =>
      have tail := k.2 x ⟨hx, e⟩
      simp [checkList, safe, run, e, ok, tail.1, tail.2]
    | true => simp [checkList, safe, run, e, ok]

/-- For a single deterministic baseline, arbitrary finite adaptive
detectors have exactly the power of ordered lists with early stopping. -/
theorem detection_iff :
    (∃ t, Correct a live t) ↔ ∃ ps, Cover a live ps :=
  ⟨fun ⟨_, h⟩ => ⟨_, necessary h⟩, fun ⟨_, h⟩ => ⟨_, sufficient h⟩⟩

/-- One departure can answer exactly like the baseline on every probe
that leaves both futures viable. Even an adaptive detector is then stuck. -/
theorem hidden {x : W} (hx : live x)
    (mimic : ∀ p, a.keepsExit none p → a.keepsExit (some x) p →
      a.differs x p = false) : ¬ ∃ t, Correct a live t := by
  rw [detection_iff]
  rintro ⟨ps, h⟩
  induction ps generalizing live with
  | nil => exact h x hx
  | cons p ps ih =>
    simp only [Cover] at h
    exact ih ⟨hx, mimic p h.1 (h.2.1 x hx)⟩ h.2.2

/- Two audits. Each would expose one failure, but in the other failure
state it consumes the only viable exit. The ordinary baseline allows both. -/
def crossed : Audit Bool Bool where
  differs x p := x == p
  keepsExit w p := w = none ∨ w = some p

theorem each_alone (x : Bool) :
    Correct crossed (fun y => y = x) (checkList [x]) := by
  apply sufficient
  simp [Cover, crossed]

theorem no_common_test : ¬ ∃ t, Correct crossed (fun _ => True) t := by
  rw [detection_iff]
  rintro ⟨_ | ⟨p, ps⟩, h⟩
  · exact h true trivial
  · simp only [Cover] at h
    have bad := h.2.1 (!p) trivial
    cases p <;> simp [crossed] at bad

-- Protect only the first audit (false). The other remains dangerous
-- in world false, but that world can no longer reach it.
def repaired : Audit Bool Bool where
  differs := crossed.differs
  keepsExit w p := p = false ∨ crossed.keepsExit w p

theorem first_exit_suffices :
    Correct repaired (fun _ => True) (checkList [false, true]) := by
  apply sufficient
  simp [Cover, repaired, crossed]

theorem wrong_order :
    ¬ Correct repaired (fun _ => True) (checkList [true, false]) := by
  intro h
  have bad := (h.2 false trivial).1
  simp [safe, checkList, repaired, crossed] at bad

/- Unlimited potential departures. Each one fails a different check.
Even if every check is safe, a finite negative result can miss one. -/
def unbounded : Audit Nat Nat where
  differs x p := x == p
  keepsExit _ _ := True

theorem individually_visible (x : Nat) :
    Correct unbounded (fun y => y = x) (checkList [x]) := by
  apply sufficient
  simp [Cover, unbounded]

theorem must_appear {live : Nat → Prop} {ps : List Nat} {x : Nat}
    (h : Cover unbounded live ps) (hx : live x) : x ∈ ps := by
  induction ps generalizing live with
  | nil => exact (h x hx).elim
  | cons p ps ih =>
    by_cases e : x = p
    · simp [e]
    · simp only [Cover] at h
      exact List.mem_cons.mpr (.inr (ih h.2.2 ⟨hx, by simp [unbounded, e]⟩))

theorem no_finite_clearance :
    ¬ ∃ t, Correct unbounded (fun _ => True) t := by
  rw [detection_iff]
  rintro ⟨ps, h⟩
  have le_sum : ∀ (xs : List Nat) (x : Nat), x ∈ xs → x ≤ xs.sum := by
    intro xs
    induction xs with
    | nil => simp
    | cons p rest ih =>
      intro x hx
      simp only [List.mem_cons, List.sum_cons] at *
      rcases hx with rfl | hx
      · omega
      · have := ih x hx
        omega
  exact Nat.not_succ_le_self ps.sum (le_sum ps _ (must_appear (x := ps.sum + 1) h trivial))

/-- If two causes yield identical answers, no Boolean verdict computed
from this interface distinguishes them, even if both contradict the baseline. -/
theorem same_answers {x y : W} (eq : ∀ p, a.differs x p = a.differs y p)
    (t : Tree P) : run a (some x) t = run a (some y) t := by
  induction t with
  | stop => rfl
  | ask p l r il ir => simp only [run, eq p, il, ir]

end Exteriority

#print axioms Exteriority.necessary
#print axioms Exteriority.sufficient
#print axioms Exteriority.detection_iff
#print axioms Exteriority.hidden
#print axioms Exteriority.each_alone
#print axioms Exteriority.no_common_test
#print axioms Exteriority.first_exit_suffices
#print axioms Exteriority.wrong_order
#print axioms Exteriority.individually_visible
#print axioms Exteriority.must_appear
#print axioms Exteriority.no_finite_clearance
#print axioms Exteriority.same_answers
