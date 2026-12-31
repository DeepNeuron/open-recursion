import Std

/- Affinity III. Knowledge means a guaranteed correct decision in every
   compatible world. Control trials are observations of a stable wiring. -/
namespace Experience

variable {W V Q A : Type}

/-- A perfect teacher speaking only from a view can implement any
    decoder of that view. Exact criterion for a common successful choice.
    A default is needed only on impossible views. -/
theorem teachable [Inhabited A] (view : W → V) (ok : W → A → Prop) :
    (∃ plan : V → A, ∀ w, ok w (plan (view w))) ↔
    ∀ w, ∃ a, ∀ z, view z = view w → ok z a := by
  constructor
  · rintro ⟨p,h⟩ w
    refine ⟨p (view w),fun z e => ?_⟩
    rw [← e]
    exact h z
  · intro h
    classical
    have feasible (v : V) : ∃ a, ∀ z, view z = v → ok z a := by
      by_cases hv : ∃ w, view w = v
      · obtain ⟨w,rfl⟩ := hv
        exact h w
      · exact ⟨default,fun z e => False.elim (hv ⟨z,e⟩)⟩
    exact ⟨fun v => Classical.choose (feasible v),
           fun w => Classical.choose_spec (feasible (view w)) w rfl⟩

-- An arbitrary interactive teacher. Earlier questions can depend on
-- every previous reply. Include fixed random tapes in the view or policy.
variable {R : Type}
def talk (ask : List R → Q) (reply : W → List R → Q → R) (w : W) :
    Nat → List R
  | 0 => []
  | n+1 =>
    let h := talk ask reply w n
    reply w h (ask h) :: h

theorem public_only (ask : List R → Q) (reply : W → List R → Q → R)
    (x y : W) (same : ∀ h q, reply x h q = reply y h q) (n : Nat) :
    talk ask reply x n = talk ask reply y n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [talk, ih, same]

-- Conversely, a teacher who can answer every personal query can
-- substitute for the entire experiment, including adaptive queries.
theorem substitute (ask : List R → Q) (world : W → Q → R)
    (teacher : V → Q → R) (view : W → V)
    (accurate : ∀ w q, teacher (view w) q = world w q) (w : W) (n : Nat) :
    talk ask (fun w _ => world w) w n =
    talk ask (fun v _ => teacher v) (view w) n := by
  induction n with
  | zero => rfl
  | succ n ih => simp only [talk, ih, accurate]

-- Pairwise compatibility does not suffice for a choice with several
-- acceptable answers. Three possible wrong buttons, two safe per world.
theorem pair_trap :
    (∀ i j : Fin 3, ∃ c : Fin 3, c ≠ i ∧ c ≠ j) ∧
    ¬ (∃ c : Fin 3, ∀ i : Fin 3, c ≠ i) := by
  constructor
  · intro i j
    by_cases a : (0 : Fin 3) ≠ i ∧ (0 : Fin 3) ≠ j
    · exact ⟨0,a⟩
    by_cases b : (1 : Fin 3) ≠ i ∧ (1 : Fin 3) ≠ j
    · exact ⟨1,b⟩
    exact ⟨2, by omega⟩
  · rintro ⟨c,h⟩
    exact h c rfl

section Calibration
variable [DecidableEq A]

def Wiring (f : A → A) := ∀ i j, f i = f j → i = j

-- Elementary cardinality facts, with a finite alphabet listed explicitly.
private theorem fit {xs ys : List A} (d : xs.Nodup) (sub : xs ⊆ ys) :
    xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨hx,dx⟩ := List.nodup_cons.mp d
    have hy : x ∈ ys := sub (by simp)
    have smaller : xs ⊆ ys.erase x := by
      intro z hz
      have ne : z ≠ x := by intro e; exact hx (e ▸ hz)
      exact (List.mem_erase_of_ne ne).mpr (sub (by simp [hz]))
    have n := ih dx smaller
    rw [List.length_erase_of_mem hy] at n
    have := List.length_pos_of_mem hy
    simp only [List.length_cons]
    omega

private theorem fresh (all seen : List A) (d : all.Nodup)
    (lt : seen.length < all.length) : ∃ a, a ∉ seen := by
  apply Classical.byContradiction; intro h
  have sub : all ⊆ seen := by
    intro a _
    apply Classical.byContradiction; intro e
    exact h ⟨a,e⟩
  exact Nat.not_le_of_lt lt (fit d sub)

private theorem reserve (all seen : List A) (d : all.Nodup)
    (k : Nat) (room : seen.length + k ≤ all.length) :
    ∃ goals : List A, goals.Nodup ∧ goals.length = k ∧ ∀ x ∈ goals, x ∉ seen := by
  induction k with
  | zero => exact ⟨[], by simp⟩
  | succ k ih =>
    obtain ⟨g,dg,lg,hg⟩ := ih (by omega)
    obtain ⟨x,hx⟩ := fresh all (seen ++ g) d (by simp; omega)
    simp only [List.mem_append,not_or] at hx
    refine ⟨x::g,List.nodup_cons.mpr ⟨hx.2,dg⟩,by simp [lg],?_⟩
    intro y hy
    rcases List.mem_cons.mp hy with e|t
    · subst y; exact hx.1
    · exact hg y t

omit [DecidableEq A] in
private theorem mapped (f : A → A) (inj : Wiring f) (p : List A)
    (d : p.Nodup) : (p.map f).Nodup := by
  induction p with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨h,ds⟩ := List.nodup_cons.mp d
    refine List.nodup_cons.mpr ⟨?_,ih ds⟩
    intro e
    obtain ⟨z,hz,eq⟩ := List.mem_map.mp e
    exact h (inj _ _ eq ▸ hz)

omit [DecidableEq A] in
private theorem join (xs ys : List A) (dx : xs.Nodup) (dy : ys.Nodup)
    (sep : ∀ x ∈ xs, x ∉ ys) : (xs ++ ys).Nodup := by
  induction xs with
  | nil => exact dy
  | cons x xs ih =>
    obtain ⟨h,d⟩ := List.nodup_cons.mp dx
    have n := sep x (by simp)
    exact List.nodup_cons.mpr ⟨by simp [h,n],ih d (fun z hz => sep z (by simp [hz]))⟩

def exchange (c d x : A) := if x = c then d else if x = d then c else x

private theorem exchange_ok (c d : A) : Wiring (exchange c d) := by
  have undo (x : A) : exchange c d (exchange c d x) = x := by
    unfold exchange
    split <;> split <;> simp_all <;> split <;> simp_all
  intro x y h
  rw [← undo x,← undo y,h]

-- The probe chooser may depend on the entire preceding transcript.
-- Any wiring-independent teaching or calculation can be inlined here.
abbrev Log (A : Type) := List (A × A)
def run (choose : Log A → A) (f : A → A) : Nat → Log A
  | 0 => []
  | n+1 =>
    let prev := run choose f n
    let c := choose prev
    (c,f c) :: prev

omit [DecidableEq A] in
theorem replay (choose : Log A → A) (f g : A → A) (q : Nat)
    (he : ∀ c ∈ (run choose f q).map Prod.fst, g c = f c) :
    run choose g q = run choose f q := by
  induction q with
  | zero => rfl
  | succ q ih =>
    simp only [run,List.map_cons,List.mem_cons] at he
    have tail := ih (fun c h => he c (Or.inr h))
    simp only [run,tail,he _ (Or.inl rfl)]

/-- If q+k<n, even a fully adaptive strategy fails on some wiring
    and a late target of size k. A repeated probe still costs a trial. -/
theorem necessary (all : List A) (d : all.Nodup) (q k : Nat)
    (small : q+k < all.length) (choose : Log A → A) (answer : Log A → List A → A) :
    ∃ (f : A → A) (g : List A), Wiring f ∧ g.Nodup ∧ g.length = k ∧
        f (answer (run choose f q) g) ∉ g := by
  let seen := (run choose id q).map Prod.fst
  have len (m : Nat) : (run choose id m).length = m := by
    induction m with
    | zero => rfl
    | succ m ih => simp [run,ih]
  have ls : seen.length = q := by simp [seen,len]
  obtain ⟨g,dg,lg,hg⟩ := reserve all seen d k (by omega)
  obtain ⟨z,hz⟩ := fresh all (seen ++ g) d (by simp; omega)
  simp only [List.mem_append,not_or] at hz
  let c := answer (run choose id q) g
  by_cases h : c ∈ g
  · have hs : run choose (exchange c z) q = run choose id q := by
      apply replay
      intro x hx
      have xc : x ≠ c := by intro e; exact hg c h (e ▸ hx)
      have xz : x ≠ z := by intro e; exact hz.1 (e ▸ hx)
      simp [exchange,xc,xz]
    refine ⟨exchange c z,g,exchange_ok c z,dg,lg,?_⟩
    rw [hs]
    change exchange c z c ∉ g
    simpa [exchange] using hz.2
  · exact ⟨id,g,fun _ _ e => e,dg,lg,h⟩

/-- For n-k fixed distinct probes, every observation cell admits one
    command that works for all its wirings on the given late goal. -/
theorem sufficient (all : List A) (covers : ∀ x, x ∈ all)
    (p g : List A) (dp : p.Nodup) (dg : g.Nodup)
    (enough : p.length + g.length = all.length)
    (unused : ∃ c, c ∉ p) (f : A → A) :
    ∃ c, ∀ z : A → A, Wiring z → (∀ i ∈ p, z i = f i) → z c ∈ g := by
  by_cases hit : ∃ i ∈ p, f i ∈ g
  · obtain ⟨i,hi,ok⟩ := hit
    exact ⟨i,fun z _ same => by rw [same i hi]; exact ok⟩
  obtain ⟨c,hc⟩ := unused
  refine ⟨c,?_⟩
  intro z inj same
  apply Classical.byContradiction; intro miss
  have sep : ∀ x ∈ (c::p).map z, x ∉ g := by
    intro x hx h
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp hx
    rcases List.mem_cons.mp hi with e|t
    · subst i; exact miss h
    · exact hit ⟨i,t,by rw [← same i t]; exact h⟩
  have dis := join _ _ (mapped z inj _ (List.nodup_cons.mpr ⟨hc,dp⟩)) dg sep
  have impossible := fit (ys := all) dis (fun {x} _ => covers x)
  simp only [List.length_append,List.length_map,List.length_cons] at impossible
  omega

/-- One fixed batch works for every possible late target. -/
theorem fixed_batch (all : List A) (d : all.Nodup) (covers : ∀ x, x ∈ all)
    (k : Nat) (pos : 0 < k) (le : k ≤ all.length) :
    ∃ p : List A, p.length = all.length - k ∧
      ∀ g : List A, g.Nodup → g.length = k → ∀ f : A → A,
      ∃ c, ∀ z : A → A, Wiring z → (∀ i ∈ p, z i = f i) → z c ∈ g := by
  let p := all.take (all.length - k)
  have dp : p.Nodup := d.sublist (List.take_sublist _ _)
  have size : p.length = all.length - k := by simp [p]; omega
  have outside := fresh all p d (by omega)
  refine ⟨p,size,?_⟩
  intro g dg lg f
  exact sufficient all covers p g dp dg (by omega) outside f

end Calibration
end Experience

namespace Coupling

/- A driven, publicly visible response. Two hidden orientations compose.
   Under stimulation x the learner's internal command is x XOR sensory.
   Voluntary actuation can set that command, bypassing the first stage. -/
structure Device where
  sensory : Bool
  motor : Bool

def drive (d : Device) (c : Bool) := c ^^ d.motor
def reflex (d : Device) (x : Bool) := drive d (x ^^ d.sensory)
def other (d : Device) : Device := ⟨!d.sensory,!d.motor⟩

-- Any teacher using only the complete reflex map, including arbitrary
-- active stimulation in the lesson, gets exactly the same public view.
theorem same_map (d : Device) : reflex (other d) = reflex d := by
  funext x
  cases d with
  | mk s m => cases s <;> cases m <;> cases x <;> rfl

theorem opposite (d : Device) (c : Bool) : drive (other d) c = !(drive d c) := by
  cases d with
  | mk s m => cases m <;> cases c <;> rfl

-- V can even contain the complete response function and a transcript.
theorem no_lesson {V : Type} (teach : (Bool → Bool) → V)
    (student : V → Bool → Bool) (d : Device) (target : Bool) :
    let command := fun w => student (teach (reflex w)) target
    drive d (command d) = target ↔ drive (other d) (command (other d)) ≠ target := by
  dsimp only
  rw [same_map,opposite]
  cases drive d (student (teach (reflex d)) target) <;> cases target <;> decide

-- One chosen command, even before the target is known, breaks the tie.
theorem one_trial (d : Device) (c target : Bool) :
    drive d (target ^^ drive d c ^^ c) = target := by
  cases d with
  | mk s m => cases m <;> cases c <;> cases target <;> rfl

-- A passive route works as soon as the intermediate command is readable.
-- This also models a tutor who can supply the sensory orientation.
theorem tap (d : Device) (x target : Bool) :
    drive d (target ^^ reflex d x ^^ (x ^^ d.sensory)) = target :=
  one_trial d (x ^^ d.sensory) target

-- If only stimulation will be needed later, observation already suffices.
theorem same_interface (d : Device) (target : Bool) :
    reflex d (target ^^ reflex d false) = target := by
  cases d with
  | mk s m => cases s <;> cases m <;> cases target <;> rfl

end Coupling

namespace Advice

/- Count terminal answer sheets. A normalized exact strategy has one
   initial branch per possible message. After t fresh queries the next
   reply belongs to at most n-t remaining outputs. A repeated query adds
   no information and can be replaced by a fresh one whose reply is ignored.
   The proof is conditional on this explicit branching description. -/
inductive Tree (A : Type) where
  | leaf (answer : A)
  | node (children : List (Tree A))

variable {A : Type}

def sheets : Tree A → List A
  | .leaf a => [a]
  | .node children => children.flatMap sheets

def bounded : List Nat → Tree A → Prop
  | _, .leaf _ => True
  | [], .node _ => False
  | r :: rs, .node children =>
      children.length ≤ r ∧ ∀ c ∈ children, bounded rs c

private theorem pool (cs : List (Tree A)) (n : Nat)
    (h : ∀ c ∈ cs, (sheets c).length ≤ n) :
    (cs.flatMap sheets).length ≤ cs.length * n := by
  induction cs with
  | nil => simp
  | cons c cs ih =>
    have x := h c (by simp)
    have y := ih (fun d hd => h d (by simp [hd]))
    simp only [List.flatMap_cons,List.length_append,List.length_cons,Nat.succ_mul]
    omega

def volume : List Nat → Nat
  | [] => 1
  | r::rs => r * volume rs

theorem capacity (rs : List Nat) (t : Tree A) (ok : bounded rs t)
    (pos : ∀ r ∈ rs, 0 < r) : (sheets t).length ≤ volume rs := by
  induction rs generalizing t with
  | nil =>
    cases t with
    | leaf => simp [sheets,volume]
    | node => contradiction
  | cons r rs ih =>
    have hr := pos r (by simp)
    have hp : ∀ i ∈ rs, 0 < i := fun i h => pos i (by simp [h])
    cases t with
    | leaf a =>
      have one := ih (.leaf a) (by cases rs <;> trivial) hp
      exact Nat.le_trans one (by rw [volume]; exact Nat.le_mul_of_pos_left _ hr)
    | node cs =>
      rw [volume,sheets]
      exact Nat.le_trans (pool cs (volume rs) (fun c h => ih c (ok.2 c h) hp))
        (Nat.mul_le_mul_right _ ok.1)

-- For singleton targets, the whole answer sheet determines the inverse
-- wiring. Distinct wirings must therefore fit in different leaves.
theorem exact_sheet {B : Type} (f g : B → B) (answer : B → B)
    (inj : Experience.Wiring f) (hf : ∀ t, f (answer t) = t)
    (hg : ∀ t, g (answer t) = t) : f = g := by
  funext x
  have e := hg (f x)
  rw [inj _ _ (hf (f x))] at e
  exact e.symm

theorem price (messages : Nat) (t : Tree A) (r : List Nat)
    (cover : 24 ≤ (sheets t).length)
    (ok : bounded (messages :: r) t)
    (pos : ∀ i ∈ messages :: r, 0 < i) :
    (r = [] → 24 ≤ messages) ∧
    (r = [4] → 6 ≤ messages) ∧
    (r = [4,3] → 2 ≤ messages) ∧
    (r = [4,3,2] → 1 ≤ messages) := by
  have h := Nat.le_trans cover (capacity _ _ ok pos)
  refine ⟨?_,?_,?_,?_⟩ <;> intro e <;> rw [e] at h <;> simp [volume] at h <;> omega

end Advice

#print axioms Experience.teachable
#print axioms Experience.public_only
#print axioms Experience.substitute
#print axioms Experience.pair_trap
#print axioms Experience.replay
#print axioms Experience.necessary
#print axioms Experience.sufficient
#print axioms Experience.fixed_batch
#print axioms Coupling.same_map
#print axioms Coupling.opposite
#print axioms Coupling.no_lesson
#print axioms Coupling.one_trial
#print axioms Coupling.tap
#print axioms Coupling.same_interface
#print axioms Advice.capacity
#print axioms Advice.exact_sheet
#print axioms Advice.price
