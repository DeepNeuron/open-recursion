import Std

namespace TraceMemory

abbrev Dev := Nat × Nat
abbrev Scene := Dev × Dev
abbrev Word := List Bool

inductive Move where
  | idle | swap | incX | incY | decX | decY
  deriving DecidableEq

open Move

def move (z : Dev) : Move → Dev
  | idle => z
  | swap => (z.2, z.1)
  | incX => (z.1 + z.2, z.2)
  | incY => (z.1, z.2 + z.1)
  | decX => if z.1 > z.2 then (z.1 - z.2, z.2) else z
  | decY => if z.2 > z.1 then (z.1, z.2 - z.1) else z

-- The source port and audible flag are fixed by each leg of the policy.
structure Rule where
  encoder : Move × Move
  reader : Option (Bool × Move) × Option (Bool × Move)
  legs : List (Bool × Bool)
  deriving DecidableEq

def push (p : Rule) (z : Dev) (b : Bool) :=
  move z (if b then p.encoder.2 else p.encoder.1)

def write (p : Rule) (z : Dev) (w : Word) := w.foldl (push p) z

def contact (p : Rule) (v : Dev) : Option (Bool × Dev) :=
  if v.1 = v.2 then none
  else (if v.1 > v.2 then p.reader.1 else p.reader.2).map
    (fun cmd => (cmd.1, move v cmd.2))

-- Fuel limits pulses per leg. On the last tick the stop check is still allowed.
-- The output list is a transcript. Neither rule can inspect it.
def pass (p : Rule) : Nat → Dev → Dev → Option (Word × Scene)
  | 0, a, b => if (contact p a).isSome then none else some ([],a,b)
  | n+1, a, b => match contact p a with
    | none => some ([],a,b)
    | some (bit, a') =>
      (pass p n a' (push p b bit)).map (fun r => (bit :: r.1,r.2))

def run (p : Rule) (n : Nat) : List (Bool × Bool) → Scene → Option (Word × Scene)
  | [], scene => some ([], scene)
  | (side, audible) :: rest, (a,b) => do
    let (out,u,v) ← if side then pass p n b a else pass p n a b
    let (more,scene) ← run p n rest (if side then (v,u) else (u,v))
    return ((if audible then out else []) ++ more, scene)

def recall (p : Rule) (n : Nat) (scene : Scene) := run p n p.legs scene

def rest (s : Nat) : Dev := (s,s)
def expose (p : Rule) (s : Nat) (w : Word) : Scene :=
  (write p (rest s) w, rest s)

def toggle (k b : Bool) := if k then !b else b

-- e chooses the tilt used for a zero. d chooses its emitted bit on x tilt.
def family (e d : Bool) : Rule where
  encoder := if e then (incY,incX) else (incX,incY)
  reader := (some (d,decX), some (!d,decY))
  legs := [(false,false),(true,true)]

def Good (z : Dev) := 0 < z.1 ∧ 0 < z.2

theorem localInverse (e d b : Bool) (z : Dev) (h : Good z) :
    Good (push (family e d) z b) ∧
    contact (family e d) (push (family e d) z b) =
      some (toggle (xor e d) b,z) := by
  obtain ⟨x,y⟩ := z
  simp [Good] at h
  cases e <;> cases d <;> cases b <;>
    simp [push, family, contact, Good, move, toggle, h.1, h.2, Nat.ne_of_gt h.1, Nat.ne_of_gt h.2,
      show ¬ y + x < x by omega] <;> omega

private theorem positive (e d : Bool) (s : Nat) (hs : 0 < s) (w : Word) :
    Good (write (family e d) (rest s) w) := by
  suffices ∀ z, Good z → Good (write (family e d) z w) from
    this (rest s) ⟨hs,hs⟩
  induction w with
  | nil => exact fun _ h => h
  | cons b w ih =>
    intro z hz
    exact ih _ (localInverse e d b z hz).1

-- The list w below runs from newest to oldest gesture.
theorem unwind (e d : Bool) (s : Nat) (hs : 0 < s) (w : Word)
    (n : Nat) (target : Dev) (enough : w.length ≤ n) :
    let p := family e d
    let pulses := w.map (toggle (xor e d))
    pass p n (write p (rest s) w.reverse) target =
      some (pulses,rest s,write p target pulses) := by
  dsimp only
  induction w generalizing n target with
  | nil =>
    cases n <;> simp [write, pass, rest, contact]
  | cons b w ih =>
    cases n with
    | zero => simp at enough
    | succ n =>
      have peel := (localInverse e d b _ (positive e d s hs w.reverse)).2
      rw [List.reverse_cons]
      simp only [write, List.foldl_append, List.foldl_cons, List.foldl_nil] at peel ⊢
      rw [pass, peel]
      have tail := ih n (push (family e d) target (toggle (xor e d) b)) (by simpa using enough)
      simp only [write] at tail
      simp only [tail, List.map_cons, List.foldl_cons]
      rfl

def relayWord (k : Bool) (w : Word) := w.reverse.map (toggle k)

theorem twice (k : Bool) (w : Word) : relayWord k (relayWord k w) = w := by
  have inv : toggle k ∘ toggle k = id := by
    funext b
    cases k <;> cases b <;> rfl
  simp [relayWord, List.map_reverse, List.map_map, inv]

theorem forward (e d : Bool) (s : Nat) (hs : 0 < s) (w : Word) (n : Nat)
    (enough : w.length ≤ n) :
    let p := family e d
    recall p n (expose p s w) = some (w, expose p s w) := by
  let k := xor e d
  have leg (v : Word) (h : v.length ≤ n) :
      pass (family e d) n (write (family e d) (rest s) v) (rest s) =
        some (relayWord k v, rest s, write (family e d) (rest s) (relayWord k v)) := by
    simpa only [List.reverse_reverse,relayWord,k] using
      unwind e d s hs v.reverse n (rest s) (by simpa using h)
  have first := leg w enough
  have second := leg (relayWord k w) (by simpa [relayWord] using enough)
  rw [twice] at second
  change run (family e d) n [(false,false),(true,true)]
    (write (family e d) (rest s) w, rest s) = _
  simp [run,first,second,expose]

end TraceMemory
