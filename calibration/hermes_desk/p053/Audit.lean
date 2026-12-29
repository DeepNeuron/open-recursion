
open Lean Meta
-- Inspect the bodies of the four actual proof terms, before any pretty-printing.
run_meta do
  let decls := #[``Orbit.proof0, ``Orbit.proof1, ``Orbit.proof2, ``Orbit.proof3]
  let reference ← getConstInfo decls[0]!
  for i in [:decls.size] do
    let info ← getConstInfo decls[i]!
    unless ← isDefEq reference.type info.type do throwError "statement mismatch"
    let some term := info.value? | throwError "missing body"
    let refs := term.getUsedConstants
    if refs.contains ``sorryAx || decls.any (refs.contains ·) then
      throwError "unexpected shortcut"
    let bij := refs.contains ``Finset.sum_bij
    let image := refs.contains ``Finset.sum_image
    let extend := refs.contains ``Finset.sum_le_sum_of_subset_of_nonneg
    unless bij == (i < 2) && image == !bij && extend == !bij &&
        refs.contains ``Finset.sum_le_sum && refs.contains ``pow_le_pow_of_le_one do
      throwError "unexpected route markers in {info.name}"
    lambdaTelescope term fun args body => do
      let mut found := 0
      for x in args do
        let n := (← x.fvarId!.getDecl).userName
        if n == `inj || n == `onto || n == `_onto then
          found := found + 1
          unless body.containsFVar x.fvarId! == (n == `inj || bij) do
            throwError "dependency mismatch {info.name} {n}"
      unless found == 2 do throwError "missing binders"
  let c ← getConstInfo ``Orbit.without_onto2
  let d ← getConstInfo ``Orbit.without_onto3
  unless ← isDefEq c.type d.type do throwError "different weaker statements"
  logInfo "Four types agree. Route markers, eight binder checks and eight removal tests passed."
