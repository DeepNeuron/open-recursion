/- provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown
Frozen before model execution; author-conformance, not external review. -/
import Debt
open CIP003

def opened : Event := ⟨1, 3, .openFinding 10 7 4 5⟩
def audit1 : Event := ⟨1, 4, .audit 0⟩
def tc : Certificate := ⟨1, 1, 10, 7, 20, 1, 0, 99, 101, true, true, true⟩
def moved : Event := ⟨1, 6, .transfer 1 20 tc⟩
def rc : Certificate := ⟨1, 2, 20, 7, 20, 2, 2, 99, 102, true, true, true⟩
def paid : Event := ⟨1, 7, .remediate 2 2 rc⟩
def fc : Certificate := { rc with revision := 3, evidence := 103 }
def closed : Event := ⟨1, 8, .remediate 3 2 fc⟩
def h0 := [opened]
def h1 := h0 ++ [audit1]
def h2 := h1 ++ [moved]
def h3 := h2 ++ [paid]
def h4 := h3 ++ [closed]
def amount (h : List Event) (k i : Nat) := (view h k i).map (fun o => o.map Obligation.remaining)
def valid (h : List Event) := (replay h).isSome
def pay (c : Certificate) (n : Nat := 2) : Event := ⟨1, 7, .remediate 2 n c⟩
def req : Request := ⟨20, 7, true, true, false, false, false, false⟩
def emergency : Request := { req with essential := true, narrow := true, timeBound := true, oversight := true }

example : amount h0 3 1 = some (some 4) := by decide
example : amount h1 4 1 = some (some 4) := by decide
example : amount h2 6 1 = some (some 4) := by decide
example : amount h3 7 1 = some (some 2) := by decide
example : amount h4 8 1 = some (some 0) := by decide
example : (view h4 8 1).map (fun o => o.map Obligation.origin) = some (some 10) := by decide
example : (view h4 8 1).map (fun o => o.map Obligation.holder) = some (some 20) := by decide
example : (view h4 8 1).map (fun o => o.map Obligation.due) = some (some 5) := by decide
example : amount h4 3 1 = amount h0 3 1 := by decide
example : amount h4 2 1 = some none := by decide
example : amount h4 9 99 = some none := by decide
example : valid (h4 ++ [⟨1, 9, .openFinding 30 8 1 10⟩]) = false := by decide
example : valid (h0 ++ [⟨1, 4, .openFinding 10 7 4 5⟩]) = false := by decide
example : valid [⟨1, 3, .openFinding 10 7 0 5⟩] = false := by decide
example : valid [audit1] = false := by decide
example : valid (h2 ++ [⟨1, 7, .audit 0⟩]) = false := by decide
example : valid (h1 ++ [⟨1, 2, .audit 1⟩]) = false := by decide
example : amount (h1 ++ [⟨1, 2, .audit 1⟩]) 3 1 = none := by decide
example : valid (h1 ++ [⟨1, 6, .transfer 1 10 {tc with destination := 10}⟩]) = false := by decide
example : valid (h2 ++ [pay {rc with finding := 2}]) = false := by decide
example : valid (h2 ++ [pay {rc with revision := 1}]) = false := by decide
example : valid (h2 ++ [pay {rc with scope := 8}]) = false := by decide
example : valid (h2 ++ [pay {rc with holder := 10}]) = false := by decide
example : valid (h2 ++ [pay {rc with destination := 10}]) = false := by decide
example : valid (h2 ++ [pay {rc with tag := 1}]) = false := by decide
example : valid (h2 ++ [pay {rc with units := 1}]) = false := by decide
example : valid (h2 ++ [pay {rc with reviewer := 10}]) = false := by decide
example : valid (h2 ++ [pay {rc with reviewer := 20}]) = false := by decide
example : valid (h2 ++ [pay {rc with evidence := 101}]) = false := by decide
example : valid (h2 ++ [pay {rc with evidence := 0}]) = false := by decide
example : valid (h2 ++ [pay {rc with independent := false}]) = false := by decide
example : valid (h2 ++ [pay {rc with authorized := false}]) = false := by decide
example : valid (h2 ++ [pay {rc with accepted := false}]) = false := by decide
example : valid (h2 ++ [pay {rc with units := 0} 0]) = false := by decide
example : valid (h2 ++ [pay {rc with units := 5} 5]) = false := by decide
example : valid (h4 ++ [⟨1, 9, .remediate 4 1 {fc with revision := 4, units := 1, evidence := 104}⟩]) = false := by decide
example : amount (h4 ++ [⟨1, 9, .audit 4⟩]) 9 1 = some (some 0) := by decide
example : amount (h2 ++ [⟨2, 7, .openFinding 20 7 9 10⟩]) 7 1 = some (some 4) := by decide
example : valid (h2 ++ [⟨2, 7, .openFinding 20 7 9 10⟩, ⟨2, 8, .remediate 0 2 {rc with finding := 2, revision := 0, evidence := 101}⟩]) = false := by decide
example : (overdue h2 5 1) = some true := by decide
example : (overdue h0 4 1) = some false := by decide
example : (overdue h4 8 1) = some false := by decide
example : route h2 6 req = .withheld := by decide
example : route h4 8 req = .ordinaryReview := by decide
example : route h4 8 {req with coverage := false} = .withheld := by decide
example : route [] 8 {req with coverage := false} = .withheld := by decide
example : route h4 8 {req with mandate := false} = .withheld := by decide
example : route h2 6 emergency = .continuityReview := by decide
example : route h2 6 {emergency with oversight := false} = .withheld := by decide
example : route h2 6 {emergency with timeBound := false} = .withheld := by decide
example : route h2 6 {emergency with narrow := false} = .withheld := by decide
example : route h2 6 {emergency with essential := false} = .withheld := by decide
example : route h2 6 {emergency with mandate := false} = .withheld := by decide
example : route [audit1] 6 req = .withheld := by decide
example : route [audit1] 6 emergency = .continuityReview := by decide
example : route h2 6 {req with holder := 10} = .ordinaryReview := by decide
example : route h2 6 {req with scope := 8} = .ordinaryReview := by decide
