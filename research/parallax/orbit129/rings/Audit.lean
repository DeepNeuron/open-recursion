import Lean
import Panel
import Rings
import Terminal
import Precedence

open OrbitRings
#print axioms triangle
#print axioms reverseRing
#print axioms broken
#print axioms shortcut
#print axioms square
#print axioms OrbitRings.leaves
#print axioms proper_safe
#print axioms cycle_impossible
#print axioms safe_iff
#print axioms everyPair
#print axioms AtomicFamily.postpone
#print axioms AtomicFamily.essential_has_no_terminal
#print axioms BlockOrder.schedule_iff

-- Independent audit of elaborated de Bruijn indices before proof
-- irrelevance. Parameter slots: P X Y Z h seed join finish, then u's, v's.
open Lean Meta

private def appSlots (e : Expr) (depth : Nat) (slots : List Nat) : Bool :=
  let t := e.consumeMData
  (t.getAppFn :: t.getAppArgs.toList).map Expr.consumeMData ==
    slots.map (fun slot => mkBVar (depth - 1 - slot))

private def checkPanel (name : Name) (source : Array Nat) : MetaM Unit := do
  let some body := (← getConstInfo name).value? | throwError "missing proof"
  let mut e := body.consumeMData
  for _ in [:8] do
    unless e.isLambda do throwError "wrong telescope"
    e := e.bindingBody!.consumeMData
  let n := source.size
  for i in [:2*n] do
    unless e.isAppOfArity ``letFun 4 do throwError "missing let"
    let expected := if i < n then [5, 4] else [6, 8 + (i-n), 8 + source[i-n]!]
    unless appSlots e.getAppArgs[2]! (8+i) expected do
      throwError "wrong producer in {name}, let {i}"
    let k := e.getAppArgs[3]!.consumeMData
    unless k.isLambda do throwError "missing continuation"
    e := k.bindingBody!.consumeMData
  let outputs := (List.range n).flatMap (fun i => [8+i, 8+n+i])
  unless appSlots e (8+2*n) (7 :: outputs) do throwError "wrong output slots"
  logInfo m!"checked {name} with {n} disjoint pairs"

run_meta do
  checkPanel ``triangle #[2, 0, 1]
  checkPanel ``reverseRing #[1, 2, 0]
  checkPanel ``broken #[0, 0, 1]
  checkPanel ``shortcut #[1, 0, 1]
  checkPanel ``square #[3, 0, 1, 2]
