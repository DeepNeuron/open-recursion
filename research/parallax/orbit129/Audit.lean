import Representation
import Named
import Lean

open Lean Meta

-- Compare proposition types. Equality between proofs would be uninformative
-- because of proof irrelevance. The driver separately pins the two sources.
run_meta do
  let a ← getConstInfo ``Orbit.pivot
  let b ← getConstInfo ``Orbit.pivotNamed
  unless ← isDefEq a.type b.type do throwError "different theorem types"
  let some term := b.value? | throwError "missing proof"
  if term.getUsedConstants.contains a.name then
    throwError "control delegated to baseline"
  logInfo "ORBIT129 types match and the control does not call the baseline"
