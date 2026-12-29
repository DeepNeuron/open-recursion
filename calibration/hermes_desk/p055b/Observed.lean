-- Appended after replay.py emits the released marginal counts.
-- Conditional on those counts, every compatible set of private traces
-- has the same two witnesses. No joint answers are reconstructed.
theorem twoMatchedHistories (xs : List Trace)
    (a : cnt xs revLedger = branches[1]![4]!)
    (b : cnt xs expLedger = branches[2]![4]!)
    (c : cnt xs (fun x => x.revision == rival x) = branches[1]![11]!)
    (d : cnt xs (fun x => x.expansion == rival x) = branches[2]![11]!)
    (e : cnt xs pairedPass = contrasts[3]![1]![0]!) :
    cnt xs sameOutputs = 2 := by
  have rev : branches[1]![4]! = branches[1]![11]! := by decide
  have exp : branches[2]![4]! = branches[2]![11]! := by decide
  rw [forcedAgreement xs (a.trans (rev.trans c.symm)) (b.trans (exp.trans d.symm)),e]
  decide
