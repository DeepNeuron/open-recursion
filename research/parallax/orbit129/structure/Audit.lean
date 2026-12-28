import Lean
import Limit
import Extra

namespace OrbitLoop

#print axioms larch
#print axioms aspen
#print axioms hazel
#print axioms cedar
#print axioms juniper
#print axioms elm
#print axioms local_path
#print axioms criterion
#print axioms sections
#print axioms section_add
#print axioms returns
#print axioms counts
#print axioms tables
#print axioms no_embedding
#print axioms no_gluing
#print axioms rewrites
#print axioms set_gluing
#print axioms same_fixed
#print axioms same_sections
#print axioms no_lift

-- Check the actual compiled witnesses against the circuits of the theorems.
-- The kernel checks the proofs above. This independent wiring check is meta code.
open Lean Meta

private def audit (n : Name) (t : Expr) (p : Name) : MetaM Unit := do
  let info ← getConstInfo n
  unless info.type == mkConst ``Goal do throwError "unexpected type"
  let some body := info.value? | throwError "missing proof"
  let mut e := body.consumeMData
  for _ in [:3] do
    if e.isAppOfArity ``letFun 4 then
      let k := e.getAppArgs[3]!.consumeMData
      unless k.isLambda do throwError "missing continuation"
      e := (k.bindingBody!.instantiate1 e.getAppArgs[2]!).consumeMData
  unless e.isAppOfArity ``close 8 do throwError "missing close in {n}"
  let args := e.getAppArgs
  let circuit := mkApp3 (mkConst ``Circuit.mk) args[0]! args[1]! args[2]!
  unless ← isDefEq circuit t do throwError "wrong circuit in {n}"
  for i in [:3] do
    let h := args[i+3]!.consumeMData
    unless h.isAppOfArity ``link 2 do throwError "missing link in {n}"
    unless ← isDefEq h.getAppArgs[0]! args[i]! do throwError "wrong link in {n}"
  unless args[6]!.consumeMData.isConstOf p do throwError "wrong enumeration in {n}"
  logInfo m!"{n}: circuit, three links and enumeration checked"

run_meta do
  audit ``larch (mkApp2 (mkConst ``panel) (mkConst ``S) (mkConst ``false)) ``line
  audit ``aspen (mkApp2 (mkConst ``panel) (mkConst ``N) (mkConst ``false)) ``box
  audit ``hazel (mkApp2 (mkConst ``panel) (mkConst ``S) (mkConst ``true)) ``line
  audit ``cedar (mkApp2 (mkConst ``panel) (mkConst ``N) (mkConst ``true)) ``box
  audit ``juniper (mkApp (mkConst ``triple) (mkConst ``N)) ``box
  audit ``elm (mkApp (mkConst ``triple) (mkConst ``T)) ``box

end OrbitLoop
