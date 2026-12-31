import Boundary
namespace Sovereignty
variable {C X Y : Type} [DecidableEq Y] (f : C → X) (sense : X → Y) (target : X)

/-- Read one latched state until either threshold is reached. -/
def poll (yes no : Program C Y) : Nat → Nat → Program C Y
  | 0, _ => yes
  | _+1, 0 => no
  | a+1, b+1 => .inspect fun y => if y = sense target then poll yes no a (b+1)
      else poll yes no (a+1) b
termination_by a b => a+b

theorem poll_ok (yes no : Program C Y) (x : X) (d r a b : Nat)
    (hy : sense x = sense target → r < b ∧ ∀ j ≤ r, correct f sense target yes x d j)
    (hn : sense x ≠ sense target → r < a ∧ ∀ j ≤ r, correct f sense target no x d j) :
    correct f sense target (poll sense target yes no a b) x d r := by
  cases a with
  | zero =>
    rw [poll]
    by_cases e : sense x = sense target
    · exact (hy e).2 _ (by omega)
    · have := (hn e).1; omega
  | succ a =>
    cases b with
    | zero =>
      rw [poll]
      by_cases e : sense x = sense target
      · have := (hy e).1; omega
      · exact (hn e).2 _ (by omega)
    | succ b =>
      rw [poll,correct]
      constructor
      · split
        · rename_i e
          exact poll_ok yes no x d r a (b+1) hy (fun u => False.elim (u e))
        · rename_i e
          exact poll_ok yes no x d r (a+1) b (fun u => False.elim (e u)) hn
      · intro er y
        split
        · apply poll_ok <;> intro e
          · exact ⟨by have := (hy e).1; omega,fun j h => (hy e).2 j (by omega)⟩
          · exact ⟨by have := (hn e).1; omega,fun j h => (hn e).2 j (by omega)⟩
        · apply poll_ok <;> intro e
          · exact ⟨by have := (hy e).1; omega,fun j h => (hy e).2 j (by omega)⟩
          · exact ⟨by have := (hn e).1; omega,fun j h => (hn e).2 j (by omega)⟩
termination_by a+b

/-- Count verified deliveries, not raw reports. A genuine hit can be a fluke.
Only d+1 confirmed hits certify the command's nominal effect. -/
def tryCmd (c : C) (r : Nat) (next : Program C Y) : Nat → Nat → Program C Y
  | 0, _ => .done c
  | _+1, 0 => next
  | y+1, n+1 => .send c fun _ => poll sense target
      (tryCmd c r next y (n+1)) (tryCmd c r next (y+1) n) (r+1) (r+1)
termination_by y n => y+n

theorem try_ok (sep : isolates sense target) (c : C) (r cap : Nat) (next : Program C Y)
    (skip : f c ≠ target → ∀ x d g, d ≤ cap → g ≤ r → correct f sense target next x d g)
    (x : X) (d g y n : Nat) (bound : d ≤ cap) (noise : g ≤ r)
    (lastHit : y = 0 → x = target) (pos : f c = target → d < n)
    (neg : f c ≠ target → d < y) :
    correct f sense target (tryCmd sense target c r next y n) x d g := by
  cases y with
  | zero =>
    rw [tryCmd,correct]
    exact ⟨lastHit rfl, Classical.byContradiction (fun h => by have := neg h; omega)⟩
  | succ y =>
    cases n with
    | zero =>
      rw [tryCmd]
      exact skip (fun h => by have := pos h; omega) _ _ _ bound noise
    | succ n =>
      rw [tryCmd,correct]
      intro _
      have step (z : X) (k : Nat) (budget : k < d ∨ (k = d ∧ z = f c)) :
          correct f sense target (poll sense target
            (tryCmd sense target c r next y (n+1))
            (tryCmd sense target c r next (y+1) n) (r+1) (r+1)) z k g := by
        apply poll_ok
        · intro e
          have hz := sep z e
          refine ⟨by omega,?_⟩
          intro j hj
          apply try_ok sep c r cap next skip _ _ _ _ _ (by omega) (by omega) (fun _ => hz)
          · intro h; have := pos h; omega
          · intro h
            have u := neg h
            rcases budget with dk|⟨_,he⟩
            · omega
            · exact False.elim (h (he.symm.trans hz))
        · intro ne
          refine ⟨by omega,?_⟩
          intro j hj
          apply try_ok sep c r cap next skip _ _ _ _ _ (by omega) (by omega) (by simp)
          · intro h
            have u := pos h
            rcases budget with dk|⟨_,he⟩
            · omega
            · exact False.elim (ne (congrArg sense (he.trans h)))
          · intro h; have := neg h; omega
      exact ⟨step _ _ (.inr ⟨rfl,rfl⟩),fun h z => step z _ (.inl (by omega))⟩
termination_by y+n

/-- No nominal command map or claimed receipt is an input to the policy. -/
def search (d r : Nat) : List C → Program C Y
  | [] => .missing
  | c::cs => tryCmd sense target c r (search d r cs) (d+1) (d+1)

theorem search_ok (sep : isolates sense target) (d r : Nat) (menu : List C)
    (exhaustive : ∀ c, c ∈ menu ∨ f c ≠ target)
    (x : X) (k g : Nat) (kd : k ≤ d) (gr : g ≤ r) :
    correct f sense target (search sense target d r menu) x k g := by
  induction menu generalizing x k g with
  | nil =>
    rw [search,correct]
    exact fun c => (exhaustive c).resolve_left (by simp)
  | cons c cs ih =>
    rw [search]
    refine try_ok f sense target sep c r d _ ?_ _ _ _ _ _ kd gr ?_ ?_ ?_
    · intro ne z u v hu hv
      apply ih _ z u v hu hv
      intro a
      rcases exhaustive a with m|n
      · rcases List.mem_cons.mp m with eq|mem
        · subst a; exact .inr ne
        · exact .inl mem
      · exact .inr n
    · simp
    · intro _; omega
    · intro _; omega

theorem unknown_map (sep : isolates sense target) (d r : Nat) (menu : List C)
    (complete : ∀ c, c ∈ menu) :
    ∀ (delivery : C → X) (start : X),
      correct delivery sense target (search sense target d r menu) start d r :=
  fun delivery start => search_ok delivery sense target sep d r menu
    (fun c => .inl (complete c)) start d r (Nat.le_refl _) (Nat.le_refl _)

end Sovereignty
#print axioms Sovereignty.unknown_map
