-- Concatenated with the public margins by check.sh. No response rows needed.
namespace Published

structure Starts where
  n : Nat
  wins : Nat
  ties : Nat
  losses : Nat
  can : Nat
  cannot : Nat
  both : Nat
  inverted : Nat

structure Graphs where
  n : Nat
  perfect : Nat
  reversed : Nat
  wins : Nat
  losses : Nat

structure Bank where
  missed : Starts
  once : Starts
  twice : Starts
  all : Graphs
  unbuilt : Graphs

def Starts.ok (p : Starts) : Bool :=
  p.wins + p.ties + p.losses == p.n &&
  p.both ≤ p.wins && p.inverted ≤ p.losses &&
  p.both ≤ p.can && p.both ≤ p.cannot &&
  p.can + p.cannot + p.inverted == p.n + p.both

def Graphs.ok (g : Graphs) : Bool :=
  g.wins + g.losses ≤ 2 * g.n &&
  2 * g.perfect ≤ g.wins && 2 * g.reversed ≤ g.losses

def Bank.ok (b : Bank) : Bool :=
  let m := b.missed
  let a := b.all
  let u := b.unbuilt
  let total := fun (f : Starts → Nat) => f m + f b.once + f b.twice
  let hits := total Starts.both
  let flipped := total Starts.inverted
  m.ok && b.once.ok && b.twice.ok && a.ok && u.ok &&
  a.n == 72 && total Starts.n == 2 * a.n &&
  total Starts.wins == a.wins && total Starts.losses == a.losses &&
  2 * a.perfect ≤ hits && hits ≤ a.n + a.perfect &&
  2 * a.reversed ≤ flipped && flipped ≤ a.n + a.reversed &&
  2 * u.n ≤ m.n && m.n ≤ a.n + u.n &&
  u.wins ≤ m.wins && u.losses ≤ m.losses &&
  2 * u.n + m.wins + m.losses ≤ m.n + u.wins + u.losses &&
  2 * u.perfect ≤ m.both && 2 * u.reversed ≤ m.inverted &&
  u.perfect ≤ a.perfect && u.reversed ≤ a.reversed &&
  (Graphs.mk (a.n - u.n) (a.perfect - u.perfect) (a.reversed - u.reversed)
    (a.wins - u.wins) (a.losses - u.losses)).ok

def clears (g : Graphs) : Bool :=
  16 * g.perfect > g.n && g.perfect > g.reversed && g.wins > g.losses

inductive Outcome | supports | refutes | inconclusive deriving DecidableEq

def decision (a b : Graphs) : Outcome :=
  if a.n == 0 || b.n == 0 then .inconclusive
  else if clears a && clears b then .supports else .refutes

theorem needsBoth (a b : Graphs) (h : decision a b = .supports) :
    a.n ≠ 0 ∧ b.n ≠ 0 ∧ clears a ∧ clears b := by
  simp [decision] at h
  split at h <;> simp_all

end Published

namespace Recognition

-- Every reachable endpoint has a witness, and every valid witness is unique.
def itinerary (a : Nat) : List (Nat → Nat) → List Nat
  | [] => []
  | f :: fs => f a :: itinerary (f a) fs

theorem exactWitness (a b : Nat) (fs : List (Nat → Nat)) (xs : List Nat) :
    valid a b fs xs = true ↔
    fs.foldl (fun x f => f x) a = b ∧ xs = itinerary a fs := by
  induction fs generalizing a xs with
  | nil => cases xs <;> simp [valid, itinerary]
  | cons f fs ih =>
    cases xs with
    | nil => simp [valid, itinerary]
    | cons x xs =>
      simp only [valid, Bool.and_eq_true, beq_iff_eq, ih, List.foldl_cons,
        itinerary, List.cons.injEq]
      constructor
      · rintro ⟨rfl, h, rfl⟩
        exact ⟨h, rfl, rfl⟩
      · rintro ⟨h, rfl, rfl⟩
        exact ⟨rfl, h, rfl⟩

-- On switched graphs an endpoint-only strategy wins and loses equally often.
theorem switchBalance (a b : Nat) :
    (decide (a < b)).toNat + (decide (b < a)).toNat =
    (decide (a > b)).toNat + (decide (b > a)).toNat := by
  exact Nat.add_comm _ _

end Recognition
