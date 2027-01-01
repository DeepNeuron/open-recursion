import Network

namespace Becoming

variable {V R : Type}

/-- A simultaneous display of objects and an execution visiting objects
    have different semantics. The observer can query any relation derived
    from the support and the complete network, but cannot see the tag. -/
inductive World (V : Type) where
  | display (objects : List V)
  | execution (trace : List V)

def support : World V → V → Prop
  | .display xs => fun x => x ∈ xs
  | .execution xs => fun x => x ∈ xs

def occurs : World V → Bool
  | .display _ => false
  | .execution _ => true

def evidence (query : (V → Prop) → Network V → R) (g : Network V) (w : World V) :=
  query (support w) g

/-- Even knowing an optimal network and every relation on its support
    does not decide whether an execution took place. -/
theorem noOccurrence (query : (V → Prop) → Network V → R) (g : Network V)
    (xs : List V) (valid : World V → Prop)
    (static : valid (.display xs)) (dynamic : valid (.execution xs)) :
    ¬ ∃ read : R → Bool, ∀ w, valid w → read (evidence query g w) = occurs w := by
  rintro ⟨read,h⟩
  have impossible : false = true := (h _ static).symm.trans (h _ dynamic)
  contradiction

theorem noDirection (query : (V → Prop) → Network V → R) (g : Network V)
    (xs : List V) (distinct : xs ≠ xs.reverse) :
    ¬ ∃ read : R → List V,
      read (evidence query g (.execution xs)) = xs ∧
      read (evidence query g (.execution xs.reverse)) = xs.reverse := by
  have same : support (.execution xs.reverse) = support (.execution xs) := by
    funext x
    simp [support]
  rintro ⟨read,a,b⟩
  unfold evidence at b
  rw [same] at b
  exact distinct (a.symm.trans b)

namespace Three

/-- Three profiles 00, 01 and 11 with positive feature prices. -/
inductive Site where | a | m | b
  deriving DecidableEq
open Site

def price (u v : Nat) : Site → Site → Nat
  | a, m | m, a => u
  | m, b | b, m => v
  | a, b | b, a => u + v
  | _, _ => 0

def rank : Site → Nat
  | a => 0
  | m => 1
  | b => 2

def chain : Network Site := [(a,m),(m,b)]

theorem chainConnected : Connected chain := by
  intro c solid x y
  have am : c a = c m := solid (a,m) (by simp [chain])
  have mb : c m = c b := solid (m,b) (by simp [chain])
  cases x <;> cases y <;> simp [am, mb]

/-- Each cut must be crossed. An edge crossing both pays for both. -/
private theorem payCuts (g : Network Site) (u v : Nat) :
    (if ∃ e ∈ g, (e.1 = a) ≠ (e.2 = a) then u else 0) +
    (if ∃ e ∈ g, (e.1 = b) ≠ (e.2 = b) then v else 0) ≤ cost (price u v) g := by
  classical
  induction g with
  | nil => simp [cost]
  | cons e es ih =>
    have sum : cost (price u v) (e::es) = price u v e.1 e.2 + cost (price u v) es := by
      simp [cost]
    rw [sum]
    rcases e with ⟨x,y⟩
    simp only [List.exists_mem_cons]
    cases x <;> cases y <;> simp [price] at ih ⊢ <;> omega

private theorem crossed {g : Network Site} (h : Connected g)
    (i : Site) (ne : i ≠ m) : ∃ e ∈ g, (e.1 = i) ≠ (e.2 = i) := by
  apply Classical.byContradiction
  intro no
  have solid : Solid g (fun x => decide (x = i)) := by
    intro e he
    have eq : (e.1 = i) = (e.2 = i) := by
      apply Classical.byContradiction
      exact fun diff => no ⟨e,he,diff⟩
    simp [eq]
  have impossible := h _ solid i m
  simp [Ne.symm ne] at impossible

theorem optimum (u v : Nat) : Within (price u v) chain 0 := by
  refine ⟨chainConnected, ?_⟩
  intro g h
  have bound := payCuts g u v
  rw [if_pos (crossed h a (by decide)), if_pos (crossed h b (by decide))] at bound
  simpa [chain,cost,price] using bound

theorem unavoidable {u v k : Nat} (hu : k < u) (hv : k < v)
    (g : Network Site) (h : Within (price u v) g k) : ¬ Avoids g m a b := by
  have cert : Shortcuts (price u v) rank k := by
    intro x z gap
    refine ⟨m, ?_⟩
    cases x <;> cases z <;> simp [price,rank] at gap ⊢ <;> omega
  have inj : ∀ x y, rank x = rank y → x = y := by
    intro x y
    cases x <;> cases y <;> decide
  exact noBypass (forcedMiddle h cert inj a m b (by decide) (by decide))

/-- The bound is sharp. Connect the middle to the cheaper endpoint. -/
theorem bypassAtMinimumPrice (u v : Nat) :
    ∃ g, Within (price u v) g (min u v) ∧ Avoids g m a b := by
  let t := if u ≤ v then a else b
  let g : Network Site := [(a,b), (m,t)]
  have connected : Connected g := by
    intro c solid x y
    have e : c a = c b := solid (a,b) (by simp [g])
    have f : c m = c t := solid (m,t) (by simp [g])
    have f' : c m = c b := by
      rw [f]
      unfold t
      split <;> simp [e]
    cases x <;> cases y <;> simp [e,f']
  refine ⟨g, ⟨connected, ?_⟩, .step (by decide) (by decide)
    (.inl (by simp [g])) (.stay b (by decide))⟩
  intro other ho
  have lower := (optimum u v).2 other ho
  have exactCost : cost (price u v) chain = u + v := by simp [cost,chain,price]
  rw [exactCost] at lower
  have extra : cost (price u v) g = u + v + min u v := by
    unfold g t
    split <;> simp [cost,price] <;> omega
  omega

end Three
end Becoming

#print axioms Becoming.noOccurrence
#print axioms Becoming.noDirection
#print axioms Becoming.Three.optimum
#print axioms Becoming.Three.unavoidable
#print axioms Becoming.Three.bypassAtMinimumPrice
