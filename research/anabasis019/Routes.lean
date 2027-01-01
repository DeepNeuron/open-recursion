import Counterfactual

namespace Observed

variable {S : Type} [DecidableEq S]

/-- Short-circuit OR. The route includes the first positive site if any. -/
def scan (on : S → Bool) : List S → List S
  | [] => []
  | a :: tail => a :: (if on a then [] else scan on tail)

def work (x : S) (order : List S) :=
  (scan (fun i => decide (i = x)) order).length

private theorem starts {x y z : S} {ys : List S}
    (h : work x (y :: z :: ys) = 1) : y = x := by
  by_cases e : y = x
  · exact e
  · simp [work,scan,e] at h

-- Any number of distinct sites. Knowing the work on every one-positive
-- input except one determines the entire order, including the missing rank.
theorem reconstruct (missing : S) (p q : List S) (perm : p.Perm q) (distinct : p.Nodup)
    (observed : ∀ x ∈ p, x ≠ missing → work x p = work x q) : p = q := by
  induction p generalizing q with
  | nil => exact perm.symm.eq_nil.symm
  | cons a tail ih =>
    cases tail with
    | nil => exact (List.perm_singleton.mp perm.symm).symm
    | cons t ts =>
      cases q with
      | nil => simp at perm
      | cons b rest =>
        cases rest with
        | nil => simp at perm
        | cons u us =>
          have same : a = b := by
            by_cases test : a = missing
            · by_cases bm : b = missing
              · exact test.trans bm.symm
              · have eq := observed b (perm.mem_iff.mpr (by simp)) bm
                exact starts (x := b) (by rw [eq]; simp [work,scan])
            · have eq := observed a (by simp) test
              exact (starts (x := a) (y := b) (z := u) (ys := us)
                (by rw [← eq]; simp [work,scan])).symm
          subst b
          obtain ⟨fresh,nd⟩ := List.nodup_cons.mp distinct
          apply congrArg (List.cons a)
          apply ih _ perm.cons_inv nd
          intro x hx hne
          have ax : a ≠ x := fun h => fresh (h.symm ▸ hx)
          have eq := observed x (List.mem_cons_of_mem _ hx) hne
          simpa only [work,scan, ax, decide_false, Bool.false_eq_true,
            if_false,List.length_cons,Nat.succ.injEq] using eq

-- A three-input parity controller must read all three active sites.
-- In this example the fourth physical site has no influence. The monitor
-- receives the same order after the attempt and the same old work counts.
inductive Site where | I | J | X | Y
  deriving DecidableEq
open Site

def parityOrder (swap : Bool) : List Site := if swap then [J,I,X] else [I,J,X]
def parityTrace (swap : Bool) (_ : Site → Bool) := parityOrder swap
def counts (swap : Bool) (input : Site → Bool) := (parityTrace swap input).length
def target (swap : Bool) :=
  (parityTrace swap (fun _ => false), parityTrace swap (fun _ => true))

def response (swap : Bool) (input : Site → Bool) :=
  (parityTrace swap input).foldl (fun v i => xor v (input i)) false

theorem sameResponse (input : Site → Bool) :
    response true input = response false input := by
  simp only [response, parityTrace, parityOrder, Bool.false_eq_true, if_false, if_true,
    List.foldl_cons, List.foldl_nil]
  cases input I <;> cases input J <;> cases input X <;> rfl

-- The three queried sites all matter on every input. An exact evaluator
-- cannot skip one, since changing just that site reverses the answer.
theorem active (i : Site) (input : Site → Bool) :
    response false (fun j => if j = i then !input j else input j) ≠
      response false input ↔ i ≠ Y := by
  cases i <;> simp [response, parityTrace, parityOrder] <;>
    cases input I <;> cases input J <;> cases input X <;> decide

theorem sameWork : counts true = counts false := rfl

theorem sameSites (i : Site) : i ∈ parityOrder true ↔ i ∈ parityOrder false := by
  cases i <;> decide

theorem orderHidden (post : Bool) :
    ¬∃ read : ((Site → Bool) → Nat) × Bool → List Site × List Site,
      ∀ w : Bool × Bool, read (evidence counts w) = target w.1 := by
  intro read
  have e := (recoverIff counts target post).mp read true false sameWork
  have ne : target true ≠ target false := by decide
  exact ne e

end Observed

#print axioms Observed.sharp
#print axioms Observed.indistinguishable
#print axioms Observed.recoverIff
#print axioms Observed.projectionIff
#print axioms Observed.drift
#print axioms Observed.reconstruct
#print axioms Observed.sameResponse
#print axioms Observed.active
#print axioms Observed.sameSites
#print axioms Observed.orderHidden
