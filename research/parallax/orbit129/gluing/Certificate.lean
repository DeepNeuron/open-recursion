import Lean
import Panel
import Overlap

/- The two occurrences at each layer are indexed by Bool. Each patch sends
   i to i XOR flip. Boundary labels index wires by their source. -/
namespace OrbitGluing
open ProofComparison

def Xpatch (x xy xz : Bool) : Prop := xy = x ∧ xz = x

def Ypatch (a b : Transport) (y xy yz : Bool) : Prop :=
  (xy ^^ a.xy) = (b.xy ^^ y) ∧ yz = y

def Zpatch (a b : Transport) (z yz xz : Bool) : Prop :=
  (yz ^^ a.yz) = (b.yz ^^ z) ∧ (xz ^^ a.xz) = (b.xz ^^ z) ∧ z = false

-- Each patch may choose fresh labels for its own ends of the wires.
theorem local_sections (a b : Transport) :
    (∃ x xy xz, Xpatch x xy xz) ∧
    (∃ y xy yz, Ypatch a b y xy yz) ∧
    (∃ z yz xz, Zpatch a b z yz xz) := by
  rcases a with ⟨_, _, _⟩
  rcases b with ⟨_, _, _⟩
  unfold Xpatch Ypatch Zpatch
  decide +revert

-- The root has ordered arguments, so z cannot flip.
def glues (a b : Transport) : Prop :=
  ∃ x y z xy yz xz, Xpatch x xy xz ∧ Ypatch a b y xy yz ∧ Zpatch a b z yz xz

theorem fixed_root_iff (a b : Transport) :
    glues a b ↔ loopBit a = loopBit b := by
  rcases a with ⟨_, _, _⟩
  rcases b with ⟨_, _, _⟩
  unfold glues Xpatch Ypatch Zpatch loopBit
  decide +revert

theorem obstruction : ¬ glues ⟨false,false,false⟩ ⟨false,false,true⟩ := by
  intro h
  have bad := (fixed_root_iff _ _).mp h
  exact Bool.false_ne_true bad

theorem repair : glues ⟨false,false,false⟩ ⟨true,true,false⟩ := by
  apply (fixed_root_iff _ _).mpr
  decide

#print axioms local_sections
#print axioms fixed_root_iff
#print axioms obstruction
#print axioms repair

def panel : List Transport :=
  [⟨false,false,false⟩, ⟨false,false,true⟩, ⟨false,true,false⟩, ⟨false,true,true⟩,
   ⟨true,false,false⟩, ⟨true,false,true⟩, ⟨true,true,false⟩, ⟨true,true,true⟩]

def orderedPairs := panel.flatMap fun a => panel.map fun b => (a, b)

theorem census :
    orderedPairs.length = 64 ∧
    (orderedPairs.filter fun p => loopBit p.1 == loopBit p.2).length = 32 ∧
    (orderedPairs.filter fun p => loopBit p.1 != loopBit p.2).length = 32 := by
  exact ⟨rfl, rfl, rfl⟩

#print axioms census

-- Separate elaborator audit of the actual eight terms. Compare bound indices,
-- never proof equality in Prop. Slot numbers start at zero in introduction order.
open Lean Meta

private def auditApp (term : Expr) (depth : Nat) (slots : List Nat) : MetaM Unit := do
  let t := term.consumeMData
  let actual := t.getAppFn :: t.getAppArgs.toList
  unless actual.map Expr.consumeMData == slots.map (fun s => mkBVar (depth - 1 - s)) do
    throwError "wrong producer in application at depth {depth}, expected slots {slots}"

private def inspectProof (name : Name) (w : Transport) : MetaM Unit := do
  let info ← getConstInfo name
  unless info.type == (← getConstInfo ``elm).type do throwError "interface mismatch"
  let some value := info.value? | throwError "missing body"
  let mut t := value.consumeMData
  for _ in [:8] do
    unless t.isLambda do throwError "missing parameter"
    t := t.bindingBody!.consumeMData
  let wire (base i : Nat) (flip : Bool) := base + (if flip then 1 - i else i)
  for i in [:6] do
    unless t.isAppOfArity ``letFun 4 do throwError "expected six proof lets"
    let args := t.getAppArgs
    let expected := if i < 2 then [5, 4]
      else if i < 4 then [6, wire 8 (i-2) w.xy]
      else [7, wire 8 (i-4) w.xz, wire 10 (i-4) w.yz]
    auditApp args[2]! (8+i) expected
    let k := args[3]!.consumeMData
    unless k.isLambda do throwError "expected a let continuation"
    t := k.bindingBody!.consumeMData
  unless t.isAppOfArity ``And.intro 4 &&
      (t.getAppArgs.extract 2 4).map Expr.consumeMData == #[mkBVar 1, mkBVar 0] do
    throwError "root arguments are not z₀, z₁"
  logInfo m!"Verified wiring of {name}"

run_meta do
  let names := #[``elm, ``ash, ``pine, ``fir, ``yew, ``oak, ``lime, ``cedar]
  for i in [:8] do
    let some wiring := panel[i]? | throwError "missing wiring"
    inspectProof names[i]! wiring

end OrbitGluing
