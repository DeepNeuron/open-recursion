import Std

/- Affinity II. Anonymous reasoning traces and the limits of inferring control.
   All finite arithmetic uses the kernel. No native evaluation. -/
namespace Lived

-- A single inverted channel changes a pool's parity exactly on membership.
-- No repeated channel inside one probe.
variable {C : Type} [DecidableEq C]

def parity (v : C → Bool) : List C → Bool
  | [] => false
  | i :: rest => v i ^^ parity v rest

def loaded (v : C → Bool) (fault i : C) := v i ^^ decide (i = fault)

theorem cancel (v : C → Bool) (f : C) (p : List C) (h : p.Nodup) :
    (parity (loaded v f) p ^^ parity v p) = decide (f ∈ p) := by
  induction p with
  | nil => simp [parity]
  | cons i rest ih =>
    obtain ⟨hn,ht⟩ := List.nodup_cons.mp h
    have t := ih ht
    simp only [parity, loaded] at *
    by_cases e : i = f
    · subst i
      simp [hn] at t ⊢
      cases hv : v f <;> simp_all
    · have ne := Ne.symm e
      simp [e,ne]
      cases hv : v i <;> simp_all

def update (possible : C → Prop) (p : List C) (answer : Bool) :=
  fun c => possible c ∧ decide (c ∈ p) = answer

theorem sound (v : C → Bool) (f : C) (p : List C) (h : p.Nodup)
    (possible : C → Prop) (ok : possible f) :
    update possible p (parity (loaded v f) p ^^ parity v p) f :=
  ⟨ok,(cancel v f p h).symm⟩

-- The probe at every step may depend on the complete preceding interaction.
-- A common random tape, if any, can be included in the initial state.
variable {S T Q R : Type}

def play (choose : S → Q) (reply : Q → R) (step : S → Q → R → S) :
    Nat → S → List (Q × R)
  | 0,_ => []
  | n+1,s =>
    let q := choose s
    let r := reply q
    (q,r) :: play choose reply step n (step s q r)

theorem twin (a : S → Q) (b : T → Q) (r : Q → R)
    (u : S → Q → R → S) (v : T → Q → R → T)
    (rel : S → T → Prop)
    (same : ∀ s t, rel s t → a s = b t)
    (preserve : ∀ s t q y, rel s t → rel (u s q y) (v t q y))
    (n : Nat) (s : S) (t : T) (h : rel s t) :
    play a r u n s = play b r v n t := by
  induction n generalizing s t with
  | zero => rfl
  | succ n ih =>
    simp only [play, same s t h]
    rw [ih _ _ (preserve s t (b t) (r (b t)) h)]

-- Every passive row with nonoverlapping prior and demonstration has an
-- active twin. Prove a ceiling for any decision on any feature of that row.
def hits {A : Type} (xs : List A) (judge : A → Bool) :=
  (xs.filter judge).length

theorem split_hits {A : Type} (passive : List A) (fits judge : A → Bool) :
    hits (passive.filter fits) judge + hits passive (fun a => !(judge a))
      ≤ passive.length := by
  induction passive with
  | nil => simp [hits]
  | cons x xs ih =>
    unfold hits at *
    cases h : fits x <;> cases j : judge x <;> simp [h,j] at ih ⊢ <;> omega

theorem ceiling {A : Type} (passive : List A) (fits judge : A → Bool)
    (share : 5 * (passive.filter fits).length = 2 * passive.length) :
    5 * hits (passive.filter fits) judge +
    2 * hits passive (fun a => !(judge a)) ≤ 4 * passive.length := by
  have bound := split_hits passive fits judge
  have small : hits (passive.filter fits) judge ≤ (passive.filter fits).length :=
    List.length_filter_le _ _
  omega

-- After selecting the same event in each arm and rebalancing, the
-- shared fraction can change. For 180 active and 558 passive rows,
-- active and passive votes have relative weights 31 and 10.
theorem after_selection {A : Type} (passive : List A) (fits judge : A → Bool)
    (p : passive.length = 558) (a : (passive.filter fits).length = 180) :
    31 * hits (passive.filter fits) judge +
    10 * hits passive (fun x => !(judge x)) ≤ 9360 := by
  have bound := split_hits passive fits judge
  have small : hits (passive.filter fits) judge ≤ (passive.filter fits).length :=
    List.length_filter_le _ _
  omega

-- An observer shown a disjoint prior need not even know the same channels.
-- Any involutive re-pairing of a sample preserves every test count when
-- the resulting list is a permutation.
theorem repaired {A : Type} (xs : List A) (swap : A → A) (score : A → Bool)
    (perm : (xs.map swap).Perm xs) : hits xs (score ∘ swap) = hits xs score := by
  have h := (perm.filter score).length_eq
  simpa [hits, List.filter_map] using h

-- A choice protocol. Each of fifteen private priors contains two channels.
-- The demonstrator must pick two outside the prior. A script ignores it.
abbrev Pair := Fin 6 × Fin 6
def valid (p : Pair) := decide (p.1 < p.2)
def free (p d : Pair) : Bool :=
  valid d && p.1 != d.1 && p.1 != d.2 && p.2 != d.1 && p.2 != d.2

def pairs : List Pair :=
  ((List.finRange 6).flatMap fun i => (List.finRange 6).map (i,·)).filter valid

theorem share_count : pairs.length = 15 ∧
    pairs.all (fun d => decide ((pairs.filter (free d)).length = 6)) = true := by
  decide +kernel

-- Stronger than matching a twin's exact preparation. Give the observer
-- the remaining two channels. For each demonstration the correspondence
-- between disjoint priors is an involution with no fixed points.
def complement (d p : Pair) :=
  (pairs.find? fun q => free d q && free p q).getD (0,0)

theorem complements : pairs.all (fun d => (pairs.filter (free d)).all (fun p =>
    let q := complement d p
    free d q && free p q && decide (complement d q = p))) = true := by
  decide +kernel

theorem any_two : pairs.all (fun p => pairs.all (fun q =>
    pairs.any (fun d => free p d && free q d))) = true := by
  decide +kernel

theorem three : pairs.any (fun d =>
    free (0,1) d && free (2,3) d && free (4,5) d) = false := by
  decide +kernel

-- No one reply rules out a fixed script. In the next round set the
-- prior to exactly the two checks just chosen. A responsive rule must move.
theorem one_round (pick : Pair → Pair) (p : Pair) (ok : valid p)
    (legal : ∀ a, valid a → free a (pick a)) :
    ∃ script : Pair, free p script ∧ pick p = script := ⟨pick p,legal p ok,rfl⟩

theorem adaptive (pick : Pair → Pair) (legal : ∀ p, valid p → free p (pick p))
    (p : Pair) (ok : valid p) : pick (pick p) ≠ pick p := by
  have hp : valid (pick p) := by
    have h := legal p ok
    simp only [free,Bool.and_eq_true] at h
    exact h.1.1.1.1
  have h := legal (pick p) hp
  intro e
  rw [e] at h
  simp [free] at h

-- Independent vote bounds on the recorded ring histogram. For equal
-- class priors each operator row weighs 5 and each observer row 2.
abbrev Bin := Nat × Nat
-- The decision can vary by cell even for two cells with the same counts.
def correct (guess : Nat → Bin → Bool) : List Bin → Nat
  | [] => 0
  | x :: xs => (if guess xs.length x then 5*x.1 else 2*x.2) + correct guess xs
def best (xs : List Bin) := (xs.map (fun x => max (5*x.1) (2*x.2))).sum

theorem optimal (xs : List Bin) (guess : Nat → Bin → Bool) : correct guess xs ≤ best xs := by
  induction xs with
  | nil => exact Nat.le_refl _
  | cons x xs ih =>
    simp only [correct,best,List.map_cons,List.sum_cons] at *
    split <;> omega

theorem attain (xs : List Bin) :
    correct (fun _ x => decide (5*x.1 ≥ 2*x.2)) xs = best xs := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [correct,best,List.map_cons,List.sum_cons,decide_eq_true_eq] at *
    rw [ih]
    split <;> omega

def ring : List Bin := [
  (0,21),
  (0,21),
  (36,192),
  (0,72),
  (72,108),
  (0,6),
  (0,12),
  (0,36),
  (144,216),
  (72,72),
  (0,36),
  (36,36),
  (0,216),
  (0,18),
  (0,36),
  (144,144),
  (0,72),
  (36,36)]

def line : List Bin := [
  (0,34),
  (0,34),
  (72,226),
  (18,90),
  (54,78),
  (0,5),
  (0,24),
  (0,40),
  (108,156),
  (54,54),
  (0,24),
  (18,18),
  (36,36),
  (0,216),
  (0,15),
  (0,72),
  (108,108),
  (0,48),
  (36,36),
  (36,36)]

theorem census : best ring * 50 = 37 * 5400 ∧ best line * 300 = 217 * 5400 := by
  decide +kernel

#print axioms cancel
#print axioms sound
#print axioms twin
#print axioms split_hits
#print axioms ceiling
#print axioms after_selection
#print axioms repaired
#print axioms share_count
#print axioms complements
#print axioms any_two
#print axioms three
#print axioms one_round
#print axioms adaptive
#print axioms optimal
#print axioms attain
#print axioms census
end Lived
