import Std

namespace Discovery

structure World where
  a : Nat
  b : Nat
  c : Nat
  d : Nat
  deriving DecidableEq

structure Bits where
  x : Bool
  y : Bool
  z : Bool
  deriving DecidableEq, BEq

def old (w : World) : Bits := ⟨decide (w.a = w.b), decide (w.b = w.c), decide (w.c = w.d)⟩
def fresh (w : World) : Bits := ⟨decide (w.a = w.c), decide (w.a = w.d), decide (w.b = w.d)⟩
def linked (o : Bits) := o.x || o.y || o.z

-- Some triple of the four supporter seats has three distinct controllers.
def triple (i j k : Nat) := decide (i ≠ j ∧ i ≠ k ∧ j ≠ k)
def qualifies (w : World) :=
  triple w.a w.b w.c || triple w.a w.b w.d ||
  triple w.a w.c w.d || triple w.b w.c w.d

def disclose (o f : Bits) := if linked o then f.y else f.x && f.z

def decode (o : Bits) (bit : Bool) :=
  !(bit || (o.x && o.y) || (o.x && o.z) || (o.y && o.z))

-- No restriction to particular controller names or their canonical encodings.
theorem sufficient (w : World) : decode (old w) (disclose (old w) (fresh w)) = qualifies w := by
  rcases w with ⟨a,b,c,d⟩
  simp only [decode, disclose, linked, old, fresh, qualifies, triple]
  by_cases ab : a = b <;> by_cases ac : a = c <;> by_cases ad : a = d <;>
    by_cases bc : b = c <;> by_cases bd : b = d <;> by_cases cd : c = d <;>
    simp_all

-- A fixed pair of bits suffices by moving the branch to the receiver.
theorem fixedPair (w : World) :
    let bits := ((fresh w).y, (fresh w).x && (fresh w).z)
    decode (old w) (if linked (old w) then bits.1 else bits.2) = qualifies w := by
  exact sufficient w

def Separates (f : Bits → Bool) :=
  ∀ u v : World, old u = old v → qualifies u ≠ qualifies v → f (fresh u) ≠ f (fresh v)

-- With the same old records in each pair, the fresh triples 000, 101 and
-- 010 conflict pairwise. Any single context-free bit merges two vertices.
theorem impossible (f : Bits → Bool) : ¬ Separates f := by
  intro h
  have ab : f ⟨false,false,false⟩ ≠ f ⟨true,false,true⟩ :=
    h ⟨0,1,2,3⟩ ⟨0,1,0,1⟩ rfl (by decide)
  have cb : f ⟨false,true,false⟩ ≠ f ⟨true,false,true⟩ :=
    h ⟨0,1,2,0⟩ ⟨0,1,0,1⟩ rfl (by decide)
  have ac : f ⟨false,false,false⟩ ≠ f ⟨false,true,false⟩ :=
    h ⟨0,1,1,2⟩ ⟨0,1,1,0⟩ rfl (by decide)
  cases ha : f ⟨false,false,false⟩ <;> cases hb : f ⟨true,false,true⟩ <;>
    cases hc : f ⟨false,true,false⟩ <;> simp_all

-- Each new raw comparison is necessary on some pair, even with the public record.
def drop (i : Fin 3) (f : Bits) : Bool × Bool :=
  if i = 0 then (f.y, f.z) else if i = 1 then (f.x, f.z) else (f.x, f.y)

def witness (i : Fin 3) : World × World :=
  if i = 0 then (⟨0,1,0,1⟩, ⟨0,1,2,1⟩)
  else if i = 1 then (⟨0,1,1,0⟩, ⟨0,1,1,2⟩)
  else (⟨0,1,0,1⟩, ⟨0,1,0,2⟩)

theorem missingLink : ∀ i : Fin 3,
    let (u, v) := witness i
    old u = old v ∧ drop i (fresh u) = drop i (fresh v) ∧ qualifies u ≠ qualifies v := by
  decide +kernel

-- Replay proposals. The three columns are permuted for each presentation.
inductive Link | x | y | z
structure Layout where
  a : Link
  b : Link
  c : Link

def column (o : Bits) : Link → Bool
  | .x => o.x
  | .y => o.y
  | .z => o.z

structure Clause where
  gate : Char
  i : Nat
  j : Nat
  deriving DecidableEq

def evaluate (l : Layout) (o : Bits) (c : Clause) :=
  let atCol := fun (n : Nat) => column o (if n = 1 then l.a else if n = 2 then l.b else l.c)
  let a := atCol c.i
  let b := atCol c.j
  if c.gate == 'A' then a && b else if c.gate == 'O' then a || b else xor a b

abbrev Program := Clause × Clause
def report (l : Layout) (p : Program) (w : World) :=
  evaluate l (fresh w) (if linked (old w) then p.2 else p.1)

def conflicts (worlds : List World) :=
  worlds.flatMap fun u => (worlds.filter fun v =>
    old u == old v && qualifies u && !qualifies v).map fun v => (u,v)

def perfect (pairs : List (World × World)) (l : Layout) (p : Program) :=
  pairs.all fun (u,v) => report l p u != report l p v

end Discovery
