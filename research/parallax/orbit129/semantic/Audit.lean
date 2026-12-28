import Lean
import Tight

namespace OrbitCover
open V

-- The solution set after forgetting the whole graph is still different.
-- Count pointwise, so that function extensionality is unnecessary.
def line (t : Nat) : V → Nat
  | a | d | e => t
  | b | c | f => 2 - t

theorem three_solutions (w : V → Nat) :
    system straight w ↔ ∃ t : Fin 3, ∀ i, w i = line t.val i := by
  constructor
  · intro h
    have hs := (straight_iff w).mp h
    refine ⟨⟨w a, by omega⟩, ?_⟩
    intro i
    cases i <;> simp only [line] <;> omega
  · rintro ⟨t, h⟩
    apply (straight_iff _).mpr
    simp only [h, line, and_self, true_and, and_true]
    omega

theorem unique_parameter (t u : Fin 3)
    (h : ∀ i, line t.val i = line u.val i) : t = u :=
  Fin.ext (h a)

def ones (_ : V) : Nat := 1

-- Every selected subsystem is tight at all ones, which is feasible even
-- for the original problem. The common upper bound is sharp.
theorem optimal :
    (∀ i j : V, i ≠ j → ones i + ones j ≤ 2) ∧
    total ones = 6 :=
  ⟨fun _ _ _ => Nat.le_refl 2, rfl⟩

#print axioms three_solutions
#print axioms unique_parameter
#print axioms optimal
#print axioms alder
#print axioms birch
#print axioms maple
#print axioms willow

-- Cross-check the compiled terms without LeanDuet or the Python reference.
-- Only inline the three named packs. Preserve application argument order.
open Lean Meta

private def vertex (e : Expr) : MetaM V := do
  let .const n _ := e.consumeMData | throwError "expected explicit vertex"
  for (k,i) in [(``V.a,a), (``V.b,b), (``V.c,c), (``V.d,d), (``V.e,V.e), (``V.f,f)] do
    if n == k then return i
  throwError "unknown vertex"

private def audit (n : Name) (expected : List Block) : MetaM Unit := do
  let info ← getConstInfo n
  unless info.type == (← getConstInfo ``alder).type do throwError "different type"
  let some body := info.value? | throwError "missing proof"
  let mut t := body.consumeMData
  for _ in [:2] do
    unless t.isLambda do throwError "expected w and h"
    t := t.bindingBody!.consumeMData
  for _ in [:3] do
    if t.isAppOfArity ``letFun 4 then
      let k := t.getAppArgs[3]!.consumeMData
      unless k.isLambda do throwError "missing continuation"
      t := (k.bindingBody!.instantiate1 t.getAppArgs[2]!).consumeMData
  unless t.isAppOfArity ``finish 8 do throwError "expected finish"
  let mut blocks : Array Block := #[]
  for x in t.getAppArgs.extract 4 7 do
    let block := x.consumeMData
    unless block.isAppOfArity ``pack 6 do throwError "expected pack"
    let mut edges := #[]
    for y in block.getAppArgs.extract 3 6 do
      let e := y.consumeMData
      unless e.getAppNumArgs == 3 && e.getAppFn.consumeMData == mkBVar 0 do
        throwError "not a direct use of h"
      edges := edges.push (← vertex e.getAppArgs[0]!, ← vertex e.getAppArgs[1]!)
    blocks := blocks.push edges.toList
  unless blocks.toList == expected do throwError "wrong pairs in {n}"
  logInfo m!"{n}: checked nine selected inequalities"

private def reorder (s : Block) : Block := s.drop 2 ++ s.take 2
private def named (s : Block) : List Block :=
  [reorder first, reorder s, second.drop 1 ++ second.take 1]

run_meta do
  audit ``alder [first, second, straight]
  audit ``birch [first, second, crossed]
  audit ``maple (named crossed)
  audit ``willow (named straight)

end OrbitCover
