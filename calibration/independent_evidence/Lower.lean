import Prefix
namespace Evidence

def splitVote (c : Cut) (i : Idx) : Votes := fun x => side c x == side c i

theorem split_ok (c : Cut) (i : Idx) (b : Bool) :
    legal (splitVote c i) (some (c,b)) (!(b == side c i)) := by
  intro x y _ hx hy
  refine ⟨(c,b),rfl,?_,?_⟩
  · simp only [splitVote] at hx
    simp only [inside]
    exact (by decide : ∀ a t s : Bool, (a == s) ≠ (!(t == s)) → (a == t) = true) _ _ _ hx
  · simp only [splitVote] at hy
    simp only [inside]
    exact (by decide : ∀ a t s : Bool, (a == s) ≠ (!(t == s)) → (a == t) = true) _ _ _ hy

theorem vote_bound (s : Stage) (e : Nat) (l : Bills) (u : total l ≤ 2*e+1)
    (k : Idx) (f : Bool → Plan) (ok : live s e l (.vote k f)) :
    2*e+3 ≤ depth (.vote k f) + total l := by
  obtain ⟨i,j,diff,pad'⟩ := pad s
  obtain ⟨c,sep,cost⟩ := choose_cut i j diff l e u
  let v := splitVote c i
  let b := side c k
  let p : Edge := (c,b)
  let q : Edge := (c,!b)
  let t := v k
  have ag := pad' v (by simp [v,splitVote]) (by simp [v,splitVote,Ne.symm sep])
  have fee : l p + l q = mass l c := by
    simp only [p,q,mass]
    cases b <;> simp [Nat.add_comm]
  have le : mass l c ≤ total l := by
    have r : c = 0 ∨ c = 1 ∨ c = 2 := (by decide : ∀ x : Cut, x=0 ∨ x=1 ∨ x=2) c
    rcases r with rfl|rfl|rfl <;> unfold total <;> omega
  have a : legal v (some p) (!t) := split_ok c i b
  have h : legal v (some q) t := by
    have r := split_ok c i (!b)
    have eq : (!((!b) == side c i)) = t := by
      change (!((!b) == side c i)) = (b == side c i)
      cases b <;> cases side c i <;> rfl
    rw [eq] at r
    exact r
  have other : ∃ w : Votes, agrees w s ∧ w k = t ∧ legal w (some p) t := by
    have vi : v i = true := by simp [v,splitVote]
    have vj : v j = false := by simp [v,splitVote,Ne.symm sep]
    cases ht : t with
    | false =>
      have ki : k ≠ i := by intro r; exact Bool.false_ne_true (ht.symm.trans ((congrArg v r).trans vi))
      exact ⟨_,pad' _ (by simp) (by simp [Ne.symm diff]),by simp [ki],single i _ false⟩
    | true =>
      have kj : k ≠ j := by intro r; exact (Ne.symm Bool.false_ne_true) (ht.symm.trans ((congrArg v r).trans vj))
      exact ⟨_,pad' _ (by simp [diff]) (by simp),by simp [kj],single j _ true⟩
  obtain ⟨w,wa,wk,wl⟩ := other
  have x := ok v p _ ag a (by omega)
  have y := ok v q _ ag h (by omega)
  have z := ok w p _ wa wl (by omega)
  rw [safe] at x y
  rw [safe,wk] at z
  have ne : (!t) ≠ t := by cases t <;> decide
  have r := triangle ne _ _ _ x y z
  rw [depth]
  have := branch f (v k)
  omega

theorem prefix_bound (a : Plan) (s : Stage) (e : Nat) (l : Bills)
    (u : total l ≤ 2*e+1) (ok : live s e l a) :
    2*e+5 ≤ depth a + seen s + total l := by
  induction a generalizing s l with
  | done y =>
    obtain ⟨i,j,diff,w⟩ := pad s
    obtain ⟨c,_,cost⟩ := choose_cut i j diff l e u
    unfold mass at cost
    have h : survives s (some (c,true)) (.done y) :=
      fun v t ag leg => ⟨_, ok v (c,true) t ag leg (by omega)⟩
    have m := need_votes _ _ _ h
    rw [depth] at m
    cases s <;> simp [seen] at m
  | vote k f ih =>
    by_cases H : seen s < 2
    · obtain ⟨r,b,num,step⟩ := advance s k H
      have h : live r e l (f b) := by
        intro v p t ag leg bill
        have a := ok v p t (step v ag).1 leg bill
        rw [safe,(step v ag).2] at a
        exact a
      have := ih b r l u h
      have := branch f b
      rw [depth]
      omega
    · have := vote_bound s e l u k f ok
      omega
  | audit q f ih =>
    have h := next_no ok
    have inc := add_one l q
    rw [depth]
    by_cases H : total (bump l q) ≤ 2*e+1
    · have := ih false s _ H h
      omega
    · have pick : ∃ p, bump l q p ≤ e := by
        let r := bump l q
        have ht : total r ≤ 2*e+2 := by unfold r; omega
        unfold total mass at ht
        by_cases z : r (0,true) ≤ e
        · exact ⟨(0,true),z⟩
        by_cases z' : r (0,false) ≤ e
        · exact ⟨(0,false),z'⟩
        exact ⟨(1,true),by change r _ ≤ _; omega⟩
      obtain ⟨p,hp⟩ := pick
      have m := need_votes (f false) (some p) s
        (fun v t ag leg => ⟨_, h v p t ag leg hp⟩)
      omega

theorem lower (a : Plan) (e : Nat) (ok : solves e a) : 2*e+5 ≤ depth a := by
  have h : live .empty e (fun _ => 0) a := fun v p t _ leg _ => ok v (some p) t leg
  have r := prefix_bound a .empty e (fun _ => 0) (by simp [total,mass]) h
  simpa [total,mass,seen] using r
end Evidence
