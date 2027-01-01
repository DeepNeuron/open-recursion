import Authorization

open Finance002

-- Match Event declaration order in model.py. A stale confirmation at zero
-- is harmless because no initial preview exists.
def alphabet (s : State) : List Event :=
  [.preview 0, .preview 1, .confirm ⟨0, s.revision⟩, .confirm ⟨1, s.revision⟩,
   .confirm ⟨0, s.revision - 1⟩, .revoke, .lapse, .read, .consume 0, .consume 1]

def hits (s : State) : Event → Bool
  | .consume t => permits s t
  | _ => false

def walk (s : State) (depth : Nat) (out : ByteArray) : ByteArray :=
  match depth with
  | 0 => out
  | n + 1 => (alphabet s).foldl (fun acc e =>
      walk (step s e) n (acc.push (if hits s e then 49 else 48))) out

def main : IO Unit := do
  let stdout ← IO.getStdout
  stdout.write (walk {} 5 ByteArray.empty)
