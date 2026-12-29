/- provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown -/
import Independence
open CIP005
def req : Request := ⟨1, 2, 7, [10], true, true⟩
def a : Candidate := ⟨3, 7, true, true, true, false, false, [11]⟩
def b : Candidate := ⟨4, 7, true, true, true, false, false, [12]⟩
example : panel req [a,b] = true := by decide
example : panel req [a] = false := by decide
example : panel req [] = false := by decide
example : panel req [a,a] = false := by decide
example : panel req [a,{b with roots := [11]}] = false := by decide
example : panel req [a,{b with roots := [3]}] = false := by decide
example : panel req [a,{b with roots := [10]}] = false := by decide
example : panel req [a,{b with roots := [1]}] = false := by decide
example : panel req [a,{b with roots := [2]}] = false := by decide
example : panel req [a,{b with id := 1}] = false := by decide
example : panel req [a,{b with id := 2}] = false := by decide
example : panel req [a,{b with scope := 8}] = false := by decide
example : panel req [a,{b with human := false}] = false := by decide
example : panel req [a,{b with authorized := false}] = false := by decide
example : panel req [a,{b with coverage := false}] = false := by decide
example : panel req [a,{b with material := true}] = false := by decide
example : panel req [a,{b with unresolved := true}] = false := by decide
example : panel {req with mandate := false} [a,b] = false := by decide
example : panel {req with coverage := false} [a,b] = false := by decide
example : panel req [a,b,{b with id := 5, roots := [13]}] = true := by decide
example : panel req [a,b,{b with id := 5, roots := [11]}] = false := by decide
example : panel req [b,a] = true := by decide
