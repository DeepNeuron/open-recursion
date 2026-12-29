import Std

/- Each adjacent pair is (direct, skill) correctness, in task order a through j.
   Replay.lean checks these literals against every decoded row, including forced routes. -/
def evidence : List String :=
  ["01010101010101010101", "01010100010101010101", "00000001000001000000",
   "11010111010101110111", "01010101010101010101", "10000001000001000000"]

abbrev Seat := Fin 6
abbrev CaseId := Fin 10
abbrev Policy := CaseId → Bool

def correct (s : Seat) (k : CaseId) (call : Bool) : Bool :=
  ((evidence.getD s.val "").toList.getD (2*k.val + call.toNat) 'x') == '1'

def score (s : Seat) (route : Policy) : CaseId → Bool :=
  fun k => correct s k (route k)

theorem separating_task : ∀ s : Seat, ∀ b : Bool, correct s 6 b = b := by decide

-- No assumption on how routes are chosen or how many times either seat calls.
theorem matching_forces_agreement (i j : Seat) (p q : Policy)
    (h : score i p = score j q) : p 6 = q 6 := by
  have e := congrFun h 6
  simpa only [score, separating_task] using e

theorem no_complement (i j : Seat) (p q : Policy) (opp : ∀ k, p k ≠ q k) :
    score i p ≠ score j q :=
  fun h => opp 6 (matching_forces_agreement i j p q h)

-- Sharpness. Charts calls only on d, momentum on everything else.
def onD : Policy := fun k => k == 3

theorem nine_ties : ∀ k : CaseId,
    (score 1 onD k = score 2 (fun x => !onD x) k) ↔ k ≠ 6 := by decide

-- Aggregate ties need not agree on a single score bit.
theorem disjoint_scores : ∀ k : CaseId, ∀ b : Bool,
    correct 0 k b = b ∧ correct 4 k (!b) = !b := by decide

def countTrue (f : Policy) := (List.finRange 10).countP f

theorem aggregate_collision (p : Policy) (balanced : countTrue p = countTrue (fun k => !p k)) :
    countTrue (score 0 p) = countTrue (score 4 (fun k => !p k)) ∧
    ∀ k, score 0 p k ≠ score 4 (fun x => !p x) k := by
  have a : score 0 p = p := funext fun k => (disjoint_scores k (p k)).1
  have b : score 4 (fun k => !p k) = (fun k => !p k) :=
    funext fun k => (disjoint_scores k (p k)).2
  rw [a, b]
  exact ⟨balanced, fun k => by change p k ≠ !(p k); cases p k <;> decide⟩

#print axioms no_complement
#print axioms nine_ties
#print axioms aggregate_collision
