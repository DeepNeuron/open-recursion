/- provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown -/
import Opportunity
open CIP006
def a : Case := ⟨1, true, true, .none⟩
def b : Case := ⟨2, true, false, .supported⟩
def c : Case := ⟨3, true, false, .none⟩
def d : Case := ⟨4, false, true, .supported⟩
def cs := [a,b,c,d]
def gs : List Grant := [⟨1,1⟩,⟨2,1⟩,⟨3,0⟩,⟨4,0⟩]
example : floor a = 1 := by decide
example : floor b = 1 := by decide
example : floor c = 0 := by decide
example : floor d = 0 := by decide
example : floor {c with barrier := .unassessed} = 1 := by decide
example : floor {c with barrier := .disputed} = 1 := by decide
example : assess cs gs 2 = .conforming := by decide
example : assess cs gs 1 = .invalid := by decide
example : assess cs [⟨1,0⟩,⟨2,1⟩,⟨3,0⟩,⟨4,0⟩] 1 = .shortage := by decide
example : assess cs [⟨1,0⟩,⟨2,1⟩,⟨3,0⟩,⟨4,0⟩] 2 = .deficient := by decide
example : assess cs [⟨1,0⟩,⟨2,2⟩,⟨3,0⟩,⟨4,0⟩] 2 = .deficient := by decide
example : assess cs [⟨1,1⟩,⟨2,1⟩,⟨3,1⟩,⟨4,0⟩] 3 = .conforming := by decide
example : assess cs [⟨1,1⟩,⟨2,1⟩,⟨3,0⟩,⟨4,1⟩] 3 = .invalid := by decide
example : assess cs [⟨2,1⟩,⟨1,1⟩,⟨3,0⟩,⟨4,0⟩] 2 = .invalid := by decide
example : assess cs [⟨1,1⟩,⟨2,1⟩,⟨3,0⟩] 2 = .invalid := by decide
example : assess [a,a] [⟨1,1⟩,⟨1,1⟩] 2 = .invalid := by decide
example : assess [] [] 0 = .conforming := by decide
example : assess [d] [⟨4,0⟩] 0 = .conforming := by decide
example : assess [a] [⟨1,0⟩] 0 = .shortage := by decide
example : assess [a] [⟨1,0⟩] 1 = .deficient := by decide
example : assess [a] [⟨1,2⟩] 2 = .conforming := by decide
example : assess [a] [⟨1,2⟩] 1 = .invalid := by decide
