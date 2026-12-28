import Lean
import Panel
import Sharing
import Balanced
namespace OrbitSharing
#print axioms oak
#print axioms fir
#print axioms ash
#print axioms elm
#print axioms yew
#print axioms pine
#print axioms escape
#print axioms complete
#print axioms uniqueMap
#print axioms glue
#print axioms representatives
#print axioms splitFails
#print axioms minimum
#print axioms twoBits
#print axioms freeClasses
#print axioms oneBitFails

-- Cross-check the elaborated lets independently of LeanDuet and the
-- Python projection. Check indices before proof irrelevance or unfolding.
open Lean Meta

private def audit (name : Name) (row : Row) (escapes := false) : MetaM Unit := do
  let some body := (← getConstInfo name).value? | throwError "missing term"
  let mut e := body.consumeMData
  for _ in [:6] do
    unless e.isLambda do throwError "missing parameter in {name}"
    e := e.bindingBody!.consumeMData
  for i in [:3] do
    unless e.isAppOfArity ``letFun 4 do throwError "missing let in {name}"
    let term := e.getAppArgs[2]!.consumeMData
    let slots := if i < 2 then [4, 3] else
      5 :: [row.1, row.2.1, row.2.2.1, row.2.2.2].map (fun b => if b then 7 else 6)
    let actual := term.getAppFn :: term.getAppArgs.toList
    unless actual.map Expr.consumeMData == slots.map (fun slot => mkBVar (5+i-slot)) do
      throwError "wrong producer in {name} at let {i}"
    let k := e.getAppArgs[3]!.consumeMData
    unless k.isLambda do throwError "missing continuation"
    e := k.bindingBody!.consumeMData
  unless e.isAppOfArity ``And.intro 4 &&
      (e.getAppArgs.extract 2 4).map Expr.consumeMData ==
        #[mkBVar 0, mkBVar (if escapes then 2 else 0)] do
    throwError "wrong exterior uses in {name}"
  logInfo m!"Checked wiring of {name}"

run_meta do
  let a : Row := (false, false, true, true)
  let b : Row := (false, true, false, true)
  let c : Row := (false, true, true, false)
  audit ``oak a
  audit ``fir b
  audit ``ash c
  audit ``elm (flip a)
  audit ``yew (flip b)
  audit ``pine (flip c)
  audit ``escape a true

end OrbitSharing
