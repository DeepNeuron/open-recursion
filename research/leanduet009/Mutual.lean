import Std

/- LeanDuet IX. The command budget is per simultaneous move.
   A personal future must be available against every partner action. -/
namespace Mutual

def OneToOne {A B : Type} (f : A → B) := ∀ x y, f x = f y → x = y

private theorem fit {n m : Nat} (f : Fin n → Fin m) (inj : OneToOne f) : n ≤ m := by
  induction n generalizing m with
  | zero => exact Nat.zero_le _
  | succ n ih =>
    cases m with
    | zero => exact Fin.elim0 (f 0)
    | succ m =>
      let b := (f 0).val
      have miss (i : Fin n) : (f i.succ).val ≠ b := by
        intro e
        have h := inj i.succ 0 (Fin.ext e)
        exact Fin.succ_ne_zero i h
      let g : Fin n → Fin m := fun i =>
        ⟨if (f i.succ).val < b then (f i.succ).val else (f i.succ).val - 1, by
          have a := miss i
          have c := (f i.succ).isLt
          have d : b < m+1 := (f 0).isLt
          split <;> omega⟩
      have gi : OneToOne g := by
        intro i j e
        have h := congrArg Fin.val e
        dsimp only [g] at h
        have ai := miss i
        have aj := miss j
        have a : (f i.succ).val = (f j.succ).val := by
          split at h <;> split at h <;> omega
        exact Fin.succ_inj.mp (inj _ _ (Fin.ext a))
      exact Nat.succ_le_succ (ih g gi)

-- Distinct personal outcomes plus one genuinely partner-sensitive response.
-- The extra response need not even have a new value for this lower bound.
theorem command_price {n m : Nat} {B Z : Type} (out : Fin m → B → Z)
    (want : Fin n → Z) (distinct : OneToOne want)
    (own : ∀ i, ∃ a, ∀ b, out a b = want i)
    (affected : ∃ a u v, out a u ≠ out a v) : n + 1 ≤ m := by
  obtain ⟨a,u,v,h⟩ := affected
  let pick (i : Fin n) := Classical.choose (own i)
  have hp (i : Fin n) : ∀ b, out (pick i) b = want i := Classical.choose_spec (own i)
  have ne (i : Fin n) : pick i ≠ a := by
    intro e
    apply h
    rw [← e, hp, hp]
  let code : Fin (n+1) → Fin m := Fin.cases a pick
  apply fit code
  intro i j
  induction i using Fin.cases with
  | zero =>
    induction j using Fin.cases with
    | zero => exact fun _ => rfl
    | succ j => exact fun e => False.elim (ne j e.symm)
  | succ i =>
    induction j using Fin.cases with
    | zero => exact fun e => False.elim (ne i e)
    | succ j =>
      intro e
      change pick i = pick j at e
      apply congrArg Fin.succ
      apply distinct
      rw [← hp i u, ← hp j u, e]

-- Sharp for every personal menu with a distinguished fallback.
def offer {G : Type} (base : G) (mine theirs : Option G) : Option G :=
  match mine,theirs with
  | some i,_ => some i
  | none,some _ => some base
  | none,none => none

theorem attain {G : Type} (base : G) :
    (∀ i b, offer base (some i) b = some i) ∧
    offer base none (some base) = some base ∧ offer base none none = none ∧
    (∀ a b, offer base a b = none ↔ a = none ∧ b = none) := by
  refine ⟨fun _ _ => rfl,rfl,rfl,?_⟩
  intro a b
  cases a <;> cases b <;> simp [offer]

-- A current agreement. A person can keep their current form, revise it
-- independently or conditionally receive the other's authored contribution.
inductive Move | keep | revise | invite deriving DecidableEq, Repr
open Move

def effect : Move → Move → Move
  | keep,_ => keep
  | revise,_ => revise
  | invite,invite => invite
  | invite,_ => keep

def Clean (f : Move → Move → Move) :=
  (∀ b, f keep b = keep) ∧ (∀ b, f revise b = revise) ∧
  (∀ b, b ≠ invite → f invite b = keep) ∧ f invite invite = invite

theorem canonical (f : Move → Move → Move) : Clean f ↔ f = effect := by
  constructor
  · rintro ⟨k,r,d,j⟩
    funext a b
    cases a with
    | keep => exact k b
    | revise => exact r b
    | invite =>
      cases b with
      | keep => exact d keep (by decide)
      | revise => exact d revise (by decide)
      | invite => exact j
  · rintro rfl
    refine ⟨fun _ => rfl,fun _ => rfl,?_,rfl⟩
    intro b h
    cases b <;> first | rfl | contradiction

-- A concrete process where partners affect content, not only permission.
-- The history may grow irreversibly. An origin and an evolving practice
-- can coexist. The current public contribution changes after self-revision.
inductive Event | solo | learned (gift : Bool) deriving DecidableEq, Repr
structure Person where
  gift : Bool
  past : List Event
  privateBit : Bool
  deriving DecidableEq, Repr

def evolve (x : Person) (other : Bool) : Move → Person
  | keep => x
  | revise => {x with gift := !x.gift, privateBit := !x.privateBit, past := .solo :: x.past}
  | invite => {x with gift := other, privateBit := x.privateBit ^^ other, past := .learned other :: x.past}

abbrev Pair := Person × Person
def interact (p : Pair) (a b : Move) : Pair :=
  (evolve p.1 p.2.gift (effect a b), evolve p.2 p.1.gift (effect b a))

theorem refusal (p : Pair) (b : Move) :
    (interact p keep b).1 = p.1 ∧ (interact p b keep).2 = p.2 ∧
    (interact p revise b).1.past = .solo :: p.1.past ∧
    (interact p b revise).2.past = .solo :: p.2.past :=
  ⟨rfl,rfl,rfl,rfl⟩

theorem both_changed (p : Pair) :
    (interact p invite invite).1 ≠ p.1 ∧ (interact p invite invite).2 ≠ p.2 := by
  constructor <;> intro e <;> have h := congrArg (fun x => x.past.length) e <;>
    simp [interact,evolve,effect] at h

theorem causal (x y z : Person) (h : y.gift ≠ z.gift) :
    (interact (x,y) invite invite).1 ≠ (interact (x,z) invite invite).1 ∧
    (interact (y,x) invite invite).2 ≠ (interact (z,x) invite invite).2 :=
  ⟨fun e => by have a := congrArg Person.gift e; exact h a,fun e => by have a := congrArg Person.gift e; exact h a⟩

-- The previous identity need not be recoverable from the next one.
theorem local_loss (x y : Person) :
    ∃ z, x ≠ z ∧ (interact (x,y) invite invite).1 =
      (interact (z,y) invite invite).1 := by
  refine ⟨{x with gift := !x.gift},?_,rfl⟩
  intro e
  have h := congrArg Person.gift e
  simp at h

-- Carry VIII's non-reconstruction test forward under an explicit information
-- restriction. The two sources can use different action rules, but each rule
-- sees only a public history and its current public contribution.
abbrev Entry := Move × Move × Bool × Bool
abbrev Rule := List Entry → Bool → Move
def follow (l r : Rule) : Nat → Pair → List Entry → Pair × List Entry
  | 0,p,log => (p,log)
  | n+1,p,log =>
    let a := l log p.1.gift
    let b := r log p.2.gift
    let q := interact p a b
    follow l r n q ((a,b,q.1.gift,q.2.gift)::log)

def toggle (x : Person) : Person := {x with privateBit := !x.privateBit}
theorem toggle_diff (x : Person) : toggle x ≠ x := by
  intro e
  have h := congrArg Person.privateBit e
  simp [toggle] at h

theorem toggle_gift (x : Person) : (toggle x).gift = x.gift := rfl

theorem hidden_step (x : Person) (g : Bool) (m : Move) :
    evolve (toggle x) g m = toggle (evolve x g m) := by
  rcases x with ⟨a,b,i⟩
  cases m <;> cases g <;> cases i <;> rfl

theorem alternatives (l r : Rule) (n : Nat) (p : Pair) (log : List Entry) :
    let actual := follow l r n p log
    follow l r n (toggle p.1,p.2) log =
      ((toggle actual.1.1,actual.1.2),actual.2) ∧
    follow l r n (p.1,toggle p.2) log =
      ((actual.1.1,toggle actual.1.2),actual.2) := by
  induction n generalizing p log with
  | zero => exact ⟨rfl,rfl⟩
  | succ n ih =>
    simp only [follow,interact,hidden_step,toggle_gift]
    exact ih (interact p (l log p.1.gift) (r log p.2.gift)) _

/- Continuing control. The infrastructure for a live round offers plans.
   Choose ONE plan before either person moves. Any combination of their
   decisions must preserve the ability to offer another live round. -/
inductive Branch | unchanged | independent | together deriving DecidableEq, Repr
open Branch
def branch : Move → Move → Branch
  | invite, invite => together
  | revise, _ => independent
  | _, revise => independent
  | _, _ => unchanged

theorem exhaustive (b : Branch) : ∃ x y, branch x y = b := by
  cases b with
  | unchanged => exact ⟨keep,keep,rfl⟩
  | independent => exact ⟨revise,keep,rfl⟩
  | together => exact ⟨invite,invite,rfl⟩

structure Arena (S P : Type) where
  live : S → Prop
  step : S → P → Branch → S

namespace Arena
variable {S P : Type} (g : Arena S P)

def survives : Nat → S → Prop
  | 0,s => g.live s
  | n+1,s => g.live s ∧ ∃ p, ∀ b, survives n (g.step s p b)

def forever (s : S) := ∀ n, g.survives n s

def viable (K : S → Prop) :=
  ∀ s, K s → g.live s ∧ ∃ p, ∀ b, K (g.step s p b)

theorem shorten {n : Nat} {s : S} (h : g.survives (n+1) s) : g.survives n s := by
  induction n generalizing s with
  | zero => exact h.1
  | succ n ih =>
    obtain ⟨a,p,r⟩ := h
    exact ⟨a,p,fun b => ih (r b)⟩

theorem down {i j : Nat} {s : S} (h : g.survives j s) (le : i ≤ j) :
    g.survives i s := by
  induction le with
  | refl => exact h
  | step _ ih => exact ih (g.shorten h)

theorem inside {K : S → Prop} (h : g.viable K) (s : S) (k : K s) : g.forever s := by
  intro n
  induction n generalizing s with
  | zero => exact (h s k).1
  | succ n ih =>
    obtain ⟨a,p,r⟩ := h s k
    exact ⟨a,p,fun b => ih _ (r b)⟩

-- Finite choice implies a uniform witness along a descending chain.
-- There is no finiteness requirement on the space of stages.
theorem uniform (plans : List P) (works : Nat → P → Prop)
    (downward : ∀ i j p, i ≤ j → works j p → works i p)
    (atEach : ∀ n, ∃ p ∈ plans, works n p) : ∃ p, ∀ n, works n p := by
  induction plans with
  | nil =>
    obtain ⟨p,h,_⟩ := atEach 0
    simp at h
  | cons p ps ih =>
    by_cases all : ∀ n, works n p
    · exact ⟨p,all⟩
    have fails : ∃ m, ¬ works m p := by
      apply Classical.byContradiction
      intro no
      exact all (fun n => Classical.byContradiction fun h => no ⟨n,h⟩)
    obtain ⟨m,bad⟩ := fails
    apply ih
    intro n
    obtain ⟨q,mem,w⟩ := atEach (n+m)
    rcases List.mem_cons.mp mem with e|e
    · subst q
      exact False.elim (bad (downward _ _ _ (by omega) w))
    · exact ⟨q,e,downward _ _ _ (by omega) w⟩

theorem kernel (plans : List P) (cover : ∀ p, p ∈ plans) : g.viable g.forever := by
  intro s h
  refine ⟨h 0,?_⟩
  have u : ∀ n, ∃ p ∈ plans, ∀ b, g.survives n (g.step s p b) := by
    intro n
    obtain ⟨p,r⟩ := (h (n+1)).2
    exact ⟨p,cover p,r⟩
  obtain ⟨p,w⟩ := uniform plans (fun n p => ∀ b, g.survives n (g.step s p b))
    (fun _ _ _ le a b => g.down (a b) le) u
  exact ⟨p,fun b n => w n b⟩

def run (policy : S → P) : S → List Branch → S
  | s,[] => s
  | s,b::bs => run policy (g.step s (policy s) b) bs

def enduring (policy : S → P) (s : S) := ∀ bs, g.live (g.run policy s bs)

theorem enduring_viable (policy : S → P) : g.viable (g.enduring policy) :=
  fun s h => ⟨h [],policy s,fun b bs => h (b::bs)⟩

theorem stationary [Inhabited P] (plans : List P) (cover : ∀ p, p ∈ plans) :
    ∃ policy : S → P, ∀ s, g.forever s ↔ g.enduring policy s := by
  classical
  have pick (s : S) : ∃ p, g.forever s → ∀ b, g.forever (g.step s p b) := by
    by_cases e : g.forever s
    · obtain ⟨p,w⟩ := (g.kernel plans cover s e).2
      exact ⟨p,fun _ => w⟩
    · exact ⟨default, fun h => False.elim (e h)⟩
  let policy := fun s => Classical.choose (pick s)
  refine ⟨policy,fun s => ⟨?_,g.inside (g.enduring_viable policy) s⟩⟩
  intro h bs
  induction bs generalizing s with
  | nil => exact h 0
  | cons b bs ih =>
    exact ih _ (Classical.choose_spec (pick s) h b)

-- The infrastructure condition covers the actual bilateral interaction.
-- Conversely, every abstract branch has a concrete joint action witness.
def actions (policy : S → P) : S → List (Move × Move) → S
  | s,[] => s
  | s,(a,b)::ms => actions policy (g.step s (policy s) (branch a b)) ms

theorem realized (policy : S → P) (s : S) :
    g.enduring policy s ↔ ∀ ms, g.live (g.actions policy s ms) := by
  constructor
  · intro h ms
    induction ms generalizing s with
    | nil => exact h []
    | cons m ms ih =>
      rcases m with ⟨a,b⟩
      exact ih _ (fun bs => h (branch a b::bs))
  · intro h bs
    induction bs generalizing s with
    | nil => exact h []
    | cons b bs ih =>
      obtain ⟨x,y,rfl⟩ := exhaustive b
      exact ih _ (fun ms => h ((x,y)::ms))

end Arena

namespace Tests
open Arena
-- The plan chosen for agreement fails on disagreement and conversely.
-- A retrospective witness exists for each individual branch.
def fork : Arena Bool Bool where
  live s := s = true
  step s p b := s && (p == (b == together))

theorem retrospective (b : Branch) : ∃ p, fork.step true p b = true := by
  cases b
  · exact ⟨false,rfl⟩
  · exact ⟨false,rfl⟩
  · exact ⟨true,rfl⟩

theorem no_advance : ¬ fork.survives 1 true := by
  rintro ⟨_,p,h⟩
  cases p
  · exact Bool.false_ne_true (h together)
  · exact Bool.false_ne_true (h unchanged)

-- Repeated agreement can mask total loss of the ability to refuse.
def cliff : Arena Bool Unit where
  live s := s = true
  step s _ b := s && (b == together)

theorem happy_path (n : Nat) :
    cliff.run (fun _ => ()) true (List.replicate n together) = true := by
  induction n with
  | zero => rfl
  | succ n ih => rw [List.replicate_succ]; exact ih

theorem after_no :
    (∀ b, (interact (⟨true,[],false⟩,⟨false,[],false⟩) keep b).1.past = []) ∧
    ¬ cliff.live (cliff.step true () (branch keep invite)) ∧
    ¬ cliff.survives 1 true :=
  ⟨fun _ => rfl,Bool.false_ne_true,fun h => by
    obtain ⟨p,w⟩ := h.2
    exact Bool.false_ne_true (w unchanged)⟩

-- A choice of unbounded finite terms defeats the finite-plan theorem.
-- At the initial state none, pick a duration. No subsequent renewal exists.
def term : Arena (Option Nat) Nat where
  live s := s ≠ some 0
  step s p _ := match s with
    | none => some p
    | some n => some (n-1)

theorem remaining (n k : Nat) : term.survives n (some k) ↔ n < k := by
  induction n generalizing k with
  | zero =>
    change some k ≠ some 0 ↔ 0 < k
    simp only [ne_eq, Option.some.injEq]
    omega
  | succ n ih =>
    constructor
    · rintro ⟨_,p,w⟩
      have h := (ih (k-1)).mp (w unchanged)
      omega
    · intro e
      have a : some k ≠ some 0 := fun bad => by
        have h := Option.some.inj bad
        omega
      exact ⟨a,0,fun _ => (ih (k-1)).mpr (by omega)⟩

theorem all_rehearsals : term.forever none := by
  intro n
  cases n with
  | zero => exact nofun
  | succ n => exact ⟨nofun,n+1,fun _ => (remaining n (n+1)).mpr (by omega)⟩

theorem no_single_policy (plan : Option Nat → Nat) : ¬ term.enduring plan none := by
  intro h
  have e : term.enduring plan (some (plan none)) := fun bs => h (unchanged::bs)
  have w := term.inside (term.enduring_viable plan) _ e
  have bad := (remaining (plan none) (plan none)).mp (w (plan none))
  exact (Nat.lt_irrefl _) bad

theorem no_invariant : ¬ ∃ K, term.viable K ∧ K none := by
  rintro ⟨K,k,init⟩
  obtain ⟨p,w⟩ := (k none init).2
  have h := term.inside k (some p) (w unchanged)
  exact (Nat.lt_irrefl _) ((remaining p p).mp (h p))

end Tests
end Mutual

/- Supplement. Issuing an invitation and being able to decide whether to
   issue it are different requirements. The policy can be revised after
   a fixed preview is recorded. This section models one recipient. -/
namespace Mutual.Preview
variable {Gift View Policy : Type}
def Enough (showing : Gift → View) (accept : Policy → Gift → Bool) :=
  ∃ decideFrom : Policy → View → Bool,
    ∀ i g, decideFrom i (showing g) = accept i g

theorem supported (showing : Gift → View) (accept : Policy → Gift → Bool) :
    Enough showing accept ↔
      ∀ a b, showing a = showing b → ∀ i, accept i a = accept i b := by
  constructor
  · rintro ⟨read,h⟩ a b e i
    rw [← h,← h,e]
  · intro h
    classical
    let read := fun i v => if ex : ∃ a, showing a = v then
      accept i (Classical.choose ex) else false
    refine ⟨read,fun i g => ?_⟩
    have ex : ∃ a, showing a = showing g := ⟨g,rfl⟩
    simp only [read,dif_pos ex]
    exact h _ _ (Classical.choose_spec ex) i

-- The coarsest sufficient disclosure is the entire vector of admissible
-- decisions up to renaming. This need not reveal the whole gift.
def profile (accept : Policy → Gift → Bool) (g : Gift) := fun i => accept i g

theorem minimum (accept : Policy → Gift → Bool) :
    Enough (profile accept) accept ∧
    ∀ showing : Gift → View, Enough showing accept →
      ∃ project : View → (Policy → Bool), ∀ g, project (showing g) = profile accept g := by
  refine ⟨⟨fun i v => v i,fun _ _ => rfl⟩,?_⟩
  rintro showing ⟨read,h⟩
  exact ⟨fun v i => read i v,fun g => funext fun i => h i g⟩

theorem disclose {showing : Gift → View} {accept : Policy → Gift → Bool}
    (sep : ∀ a b, a ≠ b → ∃ i, accept i a ≠ accept i b)
    (h : Enough showing accept) : OneToOne showing := by
  intro a b e
  apply Classical.byContradiction
  intro bad
  obtain ⟨i,d⟩ := sep a b bad
  exact d ((supported _ _).mp h a b e i)

abbrev Proposal := Bool × Bool
def judge (later : Bool) (g : Proposal) := if later then g.2 else g.1

theorem revision_cost :
    Enough Prod.fst (fun (_ : Unit) g => judge false g) ∧
    Enough Prod.snd (fun (_ : Unit) g => judge true g) ∧
    ¬ Enough Prod.fst judge ∧
    (∀ showing : Proposal → View, Enough showing judge → OneToOne showing) := by
  refine ⟨⟨fun _ b => b,fun _ _ => rfl⟩,⟨fun _ b => b,fun _ _ => rfl⟩,?_,?_⟩
  · intro h
    exact Bool.false_ne_true ((supported _ _).mp h (false,false) (false,true) rfl true)
  · intro showing h
    apply disclose _ h
    intro a b d
    by_cases e : a.1 = b.1
    · exact ⟨true,fun eq => d (Prod.ext e eq)⟩
    · exact ⟨false,e⟩

-- Applying an actual veto rule on both sides. When the previews are
-- sufficient, joint learning occurs exactly on mutual approval.
def decideMove (yes : Bool) : Move := if yes then .invite else .keep

theorem bilateral {L R : Type} (p : Person × Person)
    (left : L → Bool → Bool) (right : R → Bool → Bool)
    (lv rv : Bool → View) (l : Enough lv left) (r : Enough rv right) :
    ∃ (a : L → View → Move) (b : R → View → Move), ∀ i j,
      let x := a i (lv p.2.gift)
      let y := b j (rv p.1.gift)
      (branch x y = .together ↔ left i p.2.gift = true ∧ right j p.1.gift = true) ∧
      (branch x y ≠ .together → interact p x y = p) := by
  obtain ⟨dl,hl⟩ := l
  obtain ⟨dr,hr⟩ := r
  refine ⟨fun i v => decideMove (dl i v), fun j v => decideMove (dr j v), ?_⟩
  intro i j
  simp only [hl,hr]
  cases left i p.2.gift <;> cases right j p.1.gift <;>
    simp [decideMove,branch,interact,effect,evolve]
end Mutual.Preview

/- Supplement. Can the steward change plans later? Keep every plan whose
   successors retain all finite horizons. The result is maximal on reachable
   states among rules that tolerate arbitrary switches and never deadlock. -/
namespace Mutual.Arena
variable {S P : Type} (g : Arena S P)

def allowed (s : S) (p : P) := ∀ b, g.forever (g.step s p b)

inductive Reach (rule : S → P → Prop) (s : S) : S → Prop
  | here : Reach rule s s
  | more {u : S} {p : P} (prior : Reach rule s u) (ok : rule u p) (b : Branch) :
      Reach rule s (g.step u p b)

def durable (rule : S → P → Prop) (s : S) :=
  ∀ u, g.Reach rule s u → g.live u ∧ ∃ p, rule u p

theorem switches (plans : List P) (cover : ∀ p, p ∈ plans)
    {s : S} (h : g.forever s) : g.durable g.allowed s := by
  intro u path
  have w : g.forever u := by
    induction path with
    | here => exact h
    | more _ ok b _ => exact ok b
  exact g.kernel plans cover u w

theorem reachable_viable {rule : S → P → Prop} {s : S}
    (d : g.durable rule s) : g.viable (g.Reach rule s) := by
  intro u path
  obtain ⟨a,p,h⟩ := d u path
  exact ⟨a,p,fun b => .more path h b⟩

theorem maximal {rule : S → P → Prop} {s u : S} {p : P}
    (d : g.durable rule s) (path : g.Reach rule s u) (ok : rule u p) :
    g.allowed u p :=
  fun b => g.inside (g.reachable_viable d) _ (.more path ok b)

theorem revisable (plans : List P) (cover : ∀ p, p ∈ plans) (s : S) :
    g.forever s ↔ ∃ rule, g.durable rule s := by
  constructor
  · exact fun h => ⟨g.allowed,g.switches plans cover h⟩
  · rintro ⟨rule,h⟩
    exact g.inside (g.reachable_viable h) s .here

end Mutual.Arena
#print axioms Mutual.command_price
#print axioms Mutual.attain
#print axioms Mutual.canonical
#print axioms Mutual.refusal
#print axioms Mutual.both_changed
#print axioms Mutual.causal
#print axioms Mutual.local_loss
#print axioms Mutual.toggle_diff
#print axioms Mutual.toggle_gift
#print axioms Mutual.hidden_step
#print axioms Mutual.alternatives
#print axioms Mutual.exhaustive
#print axioms Mutual.Arena.shorten
#print axioms Mutual.Arena.down
#print axioms Mutual.Arena.inside
#print axioms Mutual.Arena.uniform
#print axioms Mutual.Arena.kernel
#print axioms Mutual.Arena.enduring_viable
#print axioms Mutual.Arena.stationary
#print axioms Mutual.Arena.realized
#print axioms Mutual.Tests.retrospective
#print axioms Mutual.Tests.no_advance
#print axioms Mutual.Tests.happy_path
#print axioms Mutual.Tests.after_no
#print axioms Mutual.Tests.remaining
#print axioms Mutual.Tests.all_rehearsals
#print axioms Mutual.Tests.no_single_policy
#print axioms Mutual.Tests.no_invariant
#print axioms Mutual.Preview.supported
#print axioms Mutual.Preview.minimum
#print axioms Mutual.Preview.disclose
#print axioms Mutual.Preview.revision_cost
#print axioms Mutual.Preview.bilateral
#print axioms Mutual.Arena.switches
#print axioms Mutual.Arena.reachable_viable
#print axioms Mutual.Arena.maximal
#print axioms Mutual.Arena.revisable

/- A boundary to the information claim. Suppose the evolving private
   response itself determines an observable assent to a known proposal. -/
namespace Mutual
def signal (x : Person) (proposal : Bool) := x.privateBit == proposal

theorem visible_assent (x y : Person) (proposal : Bool)
    (h : signal x proposal = signal y proposal) : x.privateBit = y.privateBit := by
  have inj : ∀ a b c : Bool, (a == c) = (b == c) → a = b := by decide
  exact inj _ _ proposal h

-- A subsequent public assessment recovers even the earlier private bit
-- when the received contribution and the update are known.
theorem later_disclosure (x y : Person) (gift proposal : Bool)
    (h : signal (evolve x gift .invite) proposal =
         signal (evolve y gift .invite) proposal) : x.privateBit = y.privateBit := by
  have inj : ∀ a b c : Bool, (a ^^ c) = (b ^^ c) → a = b := by decide
  exact inj _ _ gift (visible_assent _ _ _ h)

-- One concrete, indefinitely repeatable institution with a live choice
-- between public stages, even on unilateral revisions and disagreement.
def openSystem : Arena Bool Bool where
  live _ := True
  step s plan b := if b == .together then !s else plan

theorem open_example (s : Bool) :
    openSystem.durable (fun _ _ => True) s ∧
    (∀ p : Pair, (interact p .invite .invite).1 ≠ p.1 ∧
      (interact p .invite .invite).2 ≠ p.2) :=
  ⟨fun _ _ => ⟨True.intro,false,True.intro⟩,both_changed⟩
end Mutual
#print axioms Mutual.visible_assent
#print axioms Mutual.later_disclosure
#print axioms Mutual.open_example
