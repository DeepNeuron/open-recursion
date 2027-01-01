import Lean.Data.Json

/- Executable cross-check of the seven public fixtures. Unlike the Python
   hitting-set search, re-evaluate all subsets after adding each probe set. -/
namespace Replay
open Lean

abbrev Names := List String

structure Probe where
  needs : Names
  yes : Names

instance : FromJson Probe where
  fromJson? value := do
    let #[_, needs, yes] ← value.getArr? | throw "expected [name, prerequisites, yes-worlds]"
    return ⟨← fromJson? needs, ← fromJson? yes⟩

structure Row where
  id : String
  contexts : Names
  worlds : List (String × Names)
  probes : List Probe
  external : List (String × Names)
  minimal_obstructions : List Names
  minimum_external_sets : List Names
  deriving FromJson

def subsets {α : Type} : List α → List (List α)
  | [] => [[]]
  | a :: rest =>
    let smaller := subsets rest
    smaller ++ smaller.map (a :: ·)

def breaks (r : Row) (group : Names) (p : Probe) : Bool :=
  let usable := group.all fun w =>
    ((r.worlds.lookup w).getD []).all fun c => !(p.needs.contains c)
  usable && group.any p.yes.contains && group.any (fun w => !p.yes.contains w)

def blocked (r : Row) (ps : List Probe) (group : Names) : Bool :=
  let ambiguous := r.contexts.any fun c =>
    let invalid := fun w => ((r.worlds.lookup w).getD []).contains c
    group.any invalid && group.any (fun w => !invalid w)
  ambiguous && !(ps.any (breaks r group))

def sameSets (a b : List Names) : Bool :=
  a.length == b.length && a.all (fun xs => b.any fun ys => xs.Perm ys |> decide)

def verify (r : Row) : Bool := Id.run do
  let groups := subsets (r.worlds.map Prod.fst)
  let allBad := groups.filter (blocked r r.probes)
  let minimal := allBad.filter fun xs =>
    !(allBad.any fun ys => ys.length < xs.length && ys.all xs.contains)
  let fixes := (subsets r.external).filter fun chosen =>
    let add := chosen.map fun p => Probe.mk [] p.2
    !(groups.any (blocked r (r.probes ++ add)))
  let best := fixes.filter fun chosen => fixes.all fun other => chosen.length <= other.length
  return sameSets minimal r.minimal_obstructions &&
    sameSets (best.map fun ps => ps.map Prod.fst) r.minimum_external_sets

def check (data : String) : Except String Nat := do
  let rows : List Row ← fromJson? (← Json.parse data)
  if rows.length != 7 then throw "fixture count changed"
  for row in rows do
    if !verify row then throw s!"jurisdiction disagreement in {row.id}"
  return rows.length
end Replay

def main (args : List String) : IO Unit := do
  let [path] := args | throw (IO.userError "expected cases.json")
  match Replay.check (← IO.FS.readFile path) with
  | .ok n => IO.println s!"Lean matched minimal obstructions and minimum repairs for {n} models."
  | .error err => throw (IO.userError err)
