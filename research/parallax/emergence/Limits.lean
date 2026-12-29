import Emergence

namespace Birth
variable {S A Y P : Type} (step : S → A → S) (read : S → Y)

def Future (s : S) := answer step read s

/-- If the immediate bit aliases two distinct futures, there are already
three different task futures. Losing a protected distinction needs a fourth
state. The cover may contain duplicates. -/
theorem four_needed (cover : List S) (all : ∀ s, s ∈ cover)
    (x y : S) (now : read x = read y)
    (later : Future step read x ≠ Future step read y)
    (protect : S → P) (u v : S) (same : Future step read u = Future step read v)
    (lost : protect u ≠ protect v) : 4 ≤ cover.length := by
  classical
  have third : ∃ z, read x ≠ read z := by
    apply Classical.byContradiction
    intro h
    have h (z : S) : read x = read z := Classical.byContradiction (fun ne => h ⟨z,ne⟩)
    exact later (funext fun w =>
      (h (w.foldl step x)).symm.trans (h (w.foldl step y)))
  obtain ⟨z,hz⟩ := third
  have xz : Future step read x ≠ Future step read z :=
    fun eq => hz (congrFun eq [])
  have yz : Future step read y ≠ Future step read z :=
    fun eq => hz (now.trans (congrFun eq []))
  have dist : [x,y,z].Pairwise (fun i j => Future step read i ≠ Future step read j) := by
    simp [later,xz,yz]
  have inj : ∀ i ∈ [x,y,z], ∀ j ∈ [x,y,z],
      Future step read i = Future step read j → i = j := by
    simp only [List.mem_cons,List.not_mem_nil,or_false]
    rintro i (rfl|rfl|rfl) j (rfl|rfl|rfl) h <;> first | rfl | contradiction | exact (later h.symm).elim | exact (xz h.symm).elim | exact (yz h.symm).elim
  have outsider : ∃ a, a ∉ [x,y,z] := by
    by_cases hu : u ∈ [x,y,z]
    · exact ⟨v, fun hv => lost (congrArg protect (inj u hu v hv same))⟩
    · exact ⟨u,hu⟩
  obtain ⟨a,ha⟩ := outsider
  have nd : [a,x,y,z].Nodup := List.nodup_cons.mpr
    ⟨ha, dist.imp (fun ne eq => ne (congrArg (Future step read) eq))⟩
  exact packing nd (fun i _ => all i)

/-- On a four-state machine, the reset and its successor both read zero,
but two steps from reset read one. Two copies of a phase can differ
on objection while agreeing on every task continuation. -/
inductive Phase | start | wait | flash | copy deriving DecidableEq
open Phase

def tick (s : Phase) (a : Bool) : Phase :=
  match s with
  | start => if a then wait else copy
  | wait => flash
  | flash => copy
  | copy => if a then wait else copy

def lamp (s : Phase) := s == flash
def objection (s : Phase) := s == copy

theorem mixed :
    lamp start = lamp wait ∧ Future tick lamp start ≠ Future tick lamp wait ∧
    Future tick lamp start = Future tick lamp copy ∧ objection start ≠ objection copy ∧
    [false].foldl tick start = copy := by
  refine ⟨rfl,fun eq => ?_,?_,by decide,rfl⟩
  · have bad : false = true := congrFun eq [true]
    contradiction
  · funext w
    cases w <;> rfl

/-- Two three-state clocks agree on all words of length at most three. -/
def clock (loop : Bool) (q : Fin 3) (_ : Bool) : Fin 3 :=
  if q == 0 then 1 else if q == 1 then 2 else if loop then 0 else 2

def pulse (q : Fin 3) := q == 1

theorem tight :
    (∀ w : List Bool, w.length < 4 →
      answer (clock true) pulse 0 w = answer (clock false) pulse 0 w) ∧
    answer (clock true) pulse 0 [false,false,false,false] ≠
      answer (clock false) pulse 0 [false,false,false,false] := by
  refine ⟨?_,by decide⟩
  intro w h
  cases w with
  | nil => rfl
  | cons _ w =>
    cases w with
    | nil => rfl
    | cons _ w =>
      cases w with
      | nil => rfl
      | cons _ w =>
        cases w with
        | nil => rfl
        | cons _ w => simp at h; omega

theorem delayed (n : Nat) (f : List Bool → Bool) :
    ∃ g : List Bool → Bool,
      (∀ w, List.length w ≤ n → f w = g w) ∧ f ≠ g := by
  refine ⟨fun w => if w.length = n+1 then !f w else f w, ?_, ?_⟩
  · intro w hw
    simp [show w.length ≠ n + 1 by omega]
  · intro eq
    have bad := congrFun eq (List.replicate (n+1) true)
    simp at bad

end Birth
