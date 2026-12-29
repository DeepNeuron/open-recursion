/- provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown -/
import Capture
open CIP004
def e : Link := ⟨1, 2, 7, .financial, .material⟩
def f : Link := ⟨2, 3, 7, .appointment, .material⟩
def g : Link := ⟨1, 3, 7, .intellectual, .bounded⟩
def h : Link := ⟨4, 5, 7, .other, .unresolved⟩
example : assess [e] 7 1 2 [[1,2]] true = .materialExposure := by decide
example : assess [e,f] 7 1 3 [[1,2,3]] true = .materialExposure := by decide
example : assess [e,f] 7 1 3 [[1,2,3]] false = .materialExposure := by decide
example : assess [e,{f with scope := 8}] 7 1 3 [[1,2,3]] true = .noRecordedMaterialWitness := by decide
example : assess [e,{f with grade := .bounded}] 7 1 3 [[1,2,3]] true = .noRecordedMaterialWitness := by decide
example : assess [e,{f with grade := .unresolved}] 7 1 3 [[1,2,3]] true = .unresolved := by decide
example : assess [g] 7 1 3 [[1,3]] true = .noRecordedMaterialWitness := by decide
example : assess [g] 7 1 3 [[1,3]] false = .unresolved := by decide
example : assess [e] 7 2 1 [[2,1]] true = .noRecordedMaterialWitness := by decide
example : assess [e] 7 1 2 [[1]] true = .noRecordedMaterialWitness := by decide
example : assess [e] 7 1 1 [[1]] true = .noRecordedMaterialWitness := by decide
example : assess [e,{e with controller := 2, dependent := 1}] 7 1 1 [[1,2,1]] true = .noRecordedMaterialWitness := by decide
example : assess [e,f] 7 1 3 [[1,3],[1,2,3]] true = .materialExposure := by decide
example : assess [e,f] 7 1 3 [] true = .noRecordedMaterialWitness := by decide
example : assess [e,f] 7 1 3 [] false = .unresolved := by decide
example : assess [e,h] 7 1 2 [[1,2]] true = .materialExposure := by decide
example : assess [h] 7 1 2 [] true = .unresolved := by decide
example : assess [{h with scope := 8}] 7 1 2 [] true = .noRecordedMaterialWitness := by decide
