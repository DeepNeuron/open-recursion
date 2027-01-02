import Distance

namespace Reflexive

-- Leave out the all-false schedule. The true branch is fully observed.
def seen : Nat → Response → Response → Nat
  | 0, _, _ => 0
  | n+1, f, g => seen n (side f false) (side g false) + dist n (side f true) (side g true)

theorem oneMissing (n : Nat) (f g : Response) : dist n f g ≤ seen n f g + 1 := by
  induction n generalizing f g with
  | zero => simp only [dist, seen]; split <;> omega
  | succ n ih =>
    rw [dist, seen]
    have lo := ih (side f false) (side g false)
    omega

theorem seenTriangle (n : Nat) (f g h : Response) :
    seen n f g ≤ seen n f h + seen n g h := by
  induction n generalizing f g h with
  | zero => simp [seen]
  | succ n ih =>
    rw [seen, seen, seen]
    have lo := ih (side f false) (side g false) (side h false)
    have hi := triangle n (side f true) (side g true) (side h true)
    omega

theorem agree (s : List Bool) (f g : Response) (eq : dist s.length f g = 0) :
    f s = g s := by
  induction s generalizing f g with
  | nil => simp [dist] at eq; exact eq
  | cons b s ih =>
    rw [List.length_cons, dist] at eq
    cases b
    · exact ih (side f false) (side g false) (by omega)
    · exact ih (side f true) (side g true) (by omega)

theorem identified (n d errors : Nat) (f g record : Response)
    (a : Limited n d f) (b : Limited n d g)
    (hf : seen n f record ≤ errors) (hg : seen n g record ≤ errors)
    (budget : 2*errors+1 < 2^(n-d)) (s : List Bool) (hs : s.length = n) :
    f s = g s := by
  have t := seenTriangle n f g record
  have u := oneMissing n f g
  have v := gap n d f g a b
  apply agree
  rw [hs]
  omega

theorem fiveReviews (f g record : Response)
    (a : Limited 5 2 f) (b : Limited 5 2 g)
    (hf : seen 5 f record ≤ 3) (hg : seen 5 g record ≤ 3) :
    f [false,false,false,false,false] = g [false,false,false,false,false] :=
  identified 5 2 3 f g record a b hf hg (by decide) _ rfl

#print axioms oneMissing
#print axioms seenTriangle
#print axioms agree
#print axioms identified
#print axioms fiveReviews
end Reflexive
