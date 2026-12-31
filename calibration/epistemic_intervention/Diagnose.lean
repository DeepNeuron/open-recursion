import Location
namespace Intervention.Location

/-- Histories are newest first. On a clean prefix a single pair remains.
Choose a pulse that splits it, then use three routes for the bypass. -/
def target : List Nat → Option (Fin 16)
  | [8,2,0] | [8,0,4] | [0,4,8] => some 1  -- AB, AC, AD
  | [0,2,4] | [2,0,8] => some 2            -- BC, BD
  | [2,4,0] => some 4                      -- CD
  | _ => none

/-- Exceptions to the default two bypass probes after a noisy prefix.
The certificate checks this finite choice table against all worlds. -/
def alternate (h : List Nat) := [
  [12,2,0], [3,4,0], [2,5,0], [3,5,0], [8,6,0], [12,6,0],
  [2,4,1], [3,4,1], [2,5,1], [3,5,1], [8,2,4], [12,2,4],
  [8,6,4], [12,6,4], [0,10,4], [8,10,4], [1,4,8], [0,5,8],
  [1,5,8], [0,4,9], [1,4,9], [0,5,9], [1,5,9], [0,2,12],
  [8,2,12], [0,10,12], [8,10,12]].contains h

def next4 (h : List Nat) : Action :=
  match target h with
  | some p => (true,⟨p,wires 0 1 2 3,by decide⟩)
  | none => (false,fourth h)
def next5 (h : List Nat) : Action :=
  match target h with
  | some p => (true,⟨p,wires 1 2 3 0,by decide⟩)
  | none => (true,if alternate h then first else ⟨3,wires 1 2 3 0,by decide⟩)
def next6 (h : List Nat) : Action :=
  match target h with
  | some p => (true,⟨p,wires 2 3 0 1,by decide⟩)
  | none => (true,if alternate h then ⟨5,wires 0 1 2 3,by decide⟩
                  else ⟨9,wires 1 2 0 3,by decide⟩)

def diagnose : Program := [fun _ => (false,first),fun _ => (false,second),
  fun _ => (false,third),next4,fun h => next5 h.tail,fun h => next6 (h.drop 2)]

def readings (w : State) (q : Action) :=
  reports (active w.1 q.1,w.2) q.2

def collision (w u : State) : Program → List Nat → Bool
  | [], _ => true
  | f :: fs, h => (readings w (f h)).any fun y =>
      (readings u (f h)).contains y && collision w u fs (y :: h)

theorem iff_collision (w u : State) (p : Program) (h : List Nat) :
    collision w u p h = true ↔ together response w u p h := by
  induction p generalizing h with
  | nil => simp [collision,together]
  | cons f fs ih =>
    rw [collision,together]
    simp only [List.any_eq_true,Bool.and_eq_true,List.contains_iff_mem,ih]
    simp [readings,reports,response,accepts,and_or_left,or_and_right]

theorem reverse_overlap (p : Program) (w u : State) (h : List Nat)
    (x : together response w u p h) : together response u w p h := by
  induction p generalizing h with
  | nil => trivial
  | cons f fs ih =>
    obtain ⟨y,a,b,t⟩ := x
    exact ⟨y,b,a,ih _ t⟩

set_option maxHeartbeats 12000000
set_option maxRecDepth 8192

theorem certificate : ∀ a b : Site, a < b → ∀ i j : Port,
    collision (a,i) (b,j) diagnose [] = false := by decide +kernel

theorem success : locates diagnose := by
  rintro ⟨a,i⟩ ⟨b,j⟩ both
  change a=b
  rcases Nat.lt_trichotomy a.val b.val with small|eq|big
  · have bad := (iff_collision _ _ _ _).mpr both
    rw [certificate a b small i j] at bad
    contradiction
  · exact Fin.ext eq
  · have bad := (iff_collision _ _ _ _).mpr (reverse_overlap _ _ _ _ both)
    rw [certificate b a big j i] at bad
    contradiction

theorem optimal : locates diagnose ∧ diagnose.length = 6 ∧
    ∀ p, locates p → 6 ≤ p.length := ⟨success,rfl,lower⟩
end Intervention.Location
#print axioms Intervention.Location.upstream_or_copy
#print axioms Intervention.Location.optimal
