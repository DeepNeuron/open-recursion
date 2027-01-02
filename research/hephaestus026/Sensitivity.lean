import Init

namespace Reflexive

variable {X : Type} [DecidableEq X]

-- Each pair is (recorded outcome, actual outcome) at one exposed schedule.
def tally (p : X × X → Bool) (rows : List (X × X)) := (rows.filter p).length

theorem accounting (q : X) (rows : List (X × X)) :
    rows.length ≤ tally (fun r => r.1 == q) rows +
      tally (fun r => r.1 != r.2) rows + tally (fun r => r.2 != q) rows := by
  induction rows with
  | nil => simp
  | cons r rs ih =>
    rcases r with ⟨x,y⟩
    simp only [tally, List.filter_cons, List.length_cons] at ih ⊢
    split <;> split <;> split <;> simp_all <;> omega

theorem unavoidable (q : X) (rows : List (X × X)) (mode budget : Nat)
    (freq : ∀ x : X, tally (fun r => r.1 == x) rows ≤ mode)
    (errors : tally (fun r => r.1 != r.2) rows ≤ budget) :
    rows.length - mode - budget ≤ tally (fun r => r.2 != q) rows := by
  have := accounting q rows
  have := freq q
  omega

-- Adding any constant shift on exposed histories and cancelling it
-- in the natural baseline leaves every exposed outcome unchanged.
theorem shift (baseline effect persistent : Int) :
    (baseline - persistent) + effect + persistent = baseline + effect := by omega

#print axioms accounting
#print axioms unavoidable
#print axioms shift
end Reflexive
