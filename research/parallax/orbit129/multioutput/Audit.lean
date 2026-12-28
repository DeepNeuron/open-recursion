import Lean
import Panel
import Identity
import Matching
import Together
#print axioms BatchCut.originalDAG
#print axioms BatchCut.leftAlone
#print axioms BatchCut.rightAlone
#print axioms BatchCut.incompatible

open MultiCut TwoOutputs
#print axioms oak
#print axioms ash
#print axioms elm
#print axioms fir
#print axioms yew
#print axioms bay
#print axioms birch
#print axioms twice
#print axioms Reentry.chain
#print axioms atomic_iff
#print axioms global_iff
#print axioms routing_iff
#print axioms keepAnchor
#print axioms contract_iff
#print axioms sameLocal
#print axioms completeOverlap
#print axioms cross_iff
#print axioms twoFail
#print axioms threeEnough
#print axioms typedPair

open Lean Meta

private def bodyOf (name : Name) (count : Nat) : MetaM Expr := do
  let some term := (← getConstInfo name).value? | throwError "missing body"
  let mut e := term.consumeMData
  for _ in [:count] do
    unless e.isLambda do throwError "missing parameter"
    e := e.bindingBody!.consumeMData
  return e

private def takeLet (e : Expr) : MetaM (Expr × Expr) := do
  unless e.isAppOfArity ``letFun 4 do throwError "missing proof let"
  let cont := e.getAppArgs[3]!.consumeMData
  unless cont.isLambda do throwError "missing continuation"
  return (e.getAppArgs[2]!.consumeMData, cont.bindingBody!.consumeMData)

private def checkRoot (e : Expr) (i j : Nat) : MetaM Unit := do
  unless e.isAppOfArity ``And.intro 4 &&
      (e.getAppArgs.extract 2 4).map Expr.consumeMData == #[mkBVar i, mkBVar j] do
    throwError "wrong conjunction sources"

-- Read the compiled binding indices. No Python, source names or rendered goals.
private def inspectPanel (name : Name) (k : Fin 6) (rev aliasing : Bool) : MetaM Unit := do
  let mut e ← bodyOf name 6
  for i in [:3] do
    let (w, rest) ← takeLet e
    unless w.isAppOfArity ``id 2 do throwError "wrapper"
    let c := w.getAppArgs[1]!.consumeMData
    unless c.isAppOfArity ``congrArg 6 do throwError "family"
    let s := c.getAppArgs[5]!.consumeMData
    unless s.isAppOfArity ``Eq.symm 4 && s.getAppArgs[3]!.consumeMData == mkBVar (2+i) do
      throwError "equality source"
    e := rest
  for j in [:(if aliasing then 1 else 2)] do
    let (app, rest) ← takeLet e
    unless app.getAppFn.consumeMData == mkBVar (3+j) && app.getAppNumArgs == 3 do
      throwError "rule head"
    for i in ([0, 1, 2] : List (Fin 3)) do
      let pos := if j == 0 then i else arm k i
      let source := if rev then 2 - pos.val else pos.val
      unless app.getAppArgs[i.val]!.consumeMData == mkBVar (2+j-source) do
        throwError "wrong producer in {name} at output {j}, argument {i.val}"
    e := rest
  checkRoot e (if aliasing then 0 else 1) 0
  logInfo m!"checked {name}"

run_meta do
  let names := #[``oak, ``ash, ``elm, ``fir, ``yew, ``bay]
  for k in [:6] do
    inspectPanel names[k]! (Fin.ofNat' 6 k) false false
  inspectPanel ``birch 3 true false
  inspectPanel ``twice 0 false true
  let mut e ← bodyOf ``Reentry.chain 7
  for i in [:3] do
    let (app, rest) ← takeLet e
    let source := if i == 0 then 3 else 0
    unless app.getAppFn.consumeMData == mkBVar 2 && app.getAppNumArgs == 1 &&
        app.getAppArgs[0]!.consumeMData == mkBVar source do throwError "chain edge"
    e := rest
  checkRoot e 2 0
  logInfo "checked chain"
