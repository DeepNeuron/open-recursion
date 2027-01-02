import Init

/-! Static tables and owner-local records. No live learner is changed. -/
namespace Transformation

abbrev Standard := Fin 3

def approve (x label : Standard) : Bool := x != label

def turn (x : Standard) (signal : Bool) : Standard :=
  ⟨(x.val + if signal then 1 else 2) % 3, Nat.mod_lt _ (by decide)⟩

def previous (y : Standard) (signal : Bool) := turn y (!signal)

theorem inverse : ∀ x b, previous (turn x b) b = x := by decide
theorem forward : ∀ y b, turn (previous y b) b = y := by decide
theorem distinct : ∀ y, previous y true ≠ previous y false := by decide

/-- Every signal changes an actual verdict. The two signals have different effects. -/
theorem influence : ∀ x, turn x true ≠ turn x false ∧
    ∀ b, approve x x = false ∧ approve (turn x b) x = true := by decide

structure Owner where
  now : Standard
  log : List Bool

def accept (a : Owner) (bit : Bool) : Owner := ⟨turn a.now bit, bit :: a.log⟩

/-- Signals are indexed by recipient, supplied by the other party.
    All four checks are made against the same proposal before either write. -/
def exchange (a b : Owner) (s t : Bool) (i j : Standard) (u v : Bool) : Owner × Owner :=
  if u && v && approve a.now i && approve b.now j then (accept a s, accept b t)
  else (a, b)

theorem veto (a b : Owner) (s t : Bool) (i j : Standard) (u v : Bool)
    (h : u = false ∨ v = false ∨ approve a.now i = false ∨ approve b.now j = false) :
    exchange a b s t i j u v = (a, b) := by
  rcases h with h | h | h | h <;> simp [exchange, h]

/-- From any pair an approved offer exists for either pair of signals.
    Hold the labels and votes fixed while varying the donated content. -/
theorem available (a b : Owner) :
    ∃ i j, ∀ s t, exchange a b s t i j true true = (accept a s, accept b t) := by
  have ok : ∀ x, approve x (turn x true) = true := by decide
  exact ⟨turn a.now true, turn b.now true, fun s t => by simp [exchange, ok]⟩

/-- The very same proposed label and terminal standard can conceal
    opposite prior verdicts when the earlier standard and signal are gone. -/
theorem no_retroactive_rule :
    ¬ ∃ judge : Standard → Standard → Bool,
      ∀ x bit label, judge (turn x bit) label = approve x label := by
  rintro ⟨judge, h⟩
  have one : judge 1 0 = false := h 0 true 0
  have two : judge 1 0 = true := h 2 false 0
  rw [one] at two
  contradiction

/-- Even retaining the signal does not establish that an explicit vote occurred. -/
theorem votes_matter (a b : Owner) :
    ∃ i j, ∀ s t, exchange a b s t i j true true ≠ exchange a b s t i j false true := by
  obtain ⟨i,j,h⟩ := available a b
  refine ⟨i,j,fun s t eq => ?_⟩
  rw [h, veto _ _ _ _ _ _ _ _ (.inl rfl)] at eq
  have len := congrArg (fun p => p.1.log.length) eq
  simp [accept] at len

section Records
variable {X P Y R : Type} (f : X → P → Y) (write : X → P → R)

/-- After separation the only inputs to the decoder are the owner's
    present standard and its retained record. -/
def Recover := ∃ read : Y → R → X, ∀ x s, read (f x s) (write x s) = x

theorem collision_iff [Inhabited X] : Recover f write ↔
    ∀ x s z t, f x s = f z t → write x s = write z t → x = z := by
  classical
  constructor
  · rintro ⟨read, h⟩ x s z t out recEq
    exact (h x s).symm.trans (by rw [out, recEq, h])
  · intro unique
    let fits := fun y r x => ∃ s, f x s = y ∧ write x s = r
    let read := fun y r => if h : ∃ x, fits y r x then Classical.choose h else default
    refine ⟨read, fun x s => ?_⟩
    have h : ∃ z, fits (f x s) (write x s) z := ⟨x,s,rfl,rfl⟩
    unfold read
    rw [dif_pos h]
    obtain ⟨t, hy, hr⟩ := Classical.choose_spec h
    exact unique _ t x s hy hr

/-- If saved before the signal, the code must color the overlap graph. -/
theorem early_iff [Inhabited X] (code : X → R) :
    Recover f (fun x _ => code x) ↔
    ∀ x z, x ≠ z → (∃ s t, f x s = f z t) → code x ≠ code z := by
  rw [collision_iff]
  constructor
  · rintro h x z ne ⟨s,t,e⟩ same
    exact ne (h x s z t e same)
  · intro h x s z t e same
    exact Classical.byContradiction (fun ne => h x z ne ⟨s,t,e⟩ same)

end Records

theorem bit_suffices : Recover turn (fun _ b => b) :=
  ⟨previous, inverse⟩

theorem no_record_fails : ¬ Recover turn (fun _ _ => ()) := by
  intro h
  have bad : (0 : Standard) = 2 := (collision_iff _ _).mp h 0 true 2 false rfl rfl
  contradiction

/-- Every pair of old standards can collide. One pre-signal bit is too small. -/
theorem early_needs_three {R : Type} (code : Standard → R)
    (h : Recover turn (fun x _ => code x)) : ∀ x z, code x = code z → x = z := by
  have overlaps : ∀ x z, ∃ s t, turn x s = turn z t := by decide
  intro x z same
  obtain ⟨s,t,out⟩ := overlaps x z
  exact (collision_iff _ _).mp h x s z t out same

theorem early_suffices : Recover turn (fun x _ => x) :=
  ⟨fun _ r => r, fun _ _ => rfl⟩

/-- Swapping is its own joint inverse. Locally the new standard carries
    no information about the old one when the partner is unavailable. -/
theorem swap_gap :
    (∀ p : Standard × Standard, p.swap.swap = p) ∧
    ¬ Recover (fun (_ : Standard) (peer : Standard) => peer) (fun _ _ => ()) := by
  refine ⟨fun _ => rfl, ?_⟩
  rintro ⟨read, h⟩
  have bad : (0 : Standard) = 1 := (h 0 0).symm.trans (h 1 0)
  contradiction

/-- Reachability by mutually accepted proposals from some empty archives. -/
inductive Reach : Owner → Owner → Prop where
  | start (x y : Standard) : Reach ⟨x, []⟩ ⟨y, []⟩
  | step {a b : Owner} (h : Reach a b) (s t : Bool)
      (ok : ∃ i j, exchange a b s t i j true true = (accept a s, accept b t)) :
      Reach (accept a s) (accept b t)

/-- No hidden exclusion of difficult histories. Every pair of equal-length
    tapes can lead to any specified pair of endpoints. -/
theorem reachable (x y : Standard) (u v : List Bool) (h : u.length = v.length) :
    Reach ⟨x,u⟩ ⟨y,v⟩ := by
  induction u generalizing v x y with
  | nil =>
    cases v with
    | nil => exact Reach.start x y
    | cons => simp at h
  | cons s u ih =>
    cases v with
    | nil => simp at h
    | cons t v =>
      have prior := ih (previous x s) (previous y t) v (by simpa using h)
      obtain ⟨i,j,ok⟩ := available ⟨previous x s,u⟩ ⟨previous y t,v⟩
      have r := Reach.step prior s t ⟨i,j,ok s t⟩
      simpa [accept, forward] using r

/-- Checkpoint 0 is the present standard. The history is newest first.
    Only indices at most the number of accepted exchanges are promised. -/
def recall (y : Standard) (bits : List Bool) (k : Nat) : Standard :=
  match bits, k with
  | b :: bs, i+1 => recall (previous y b) bs i
  | _, _ => y

theorem rewind_step (a : Owner) (s : Bool) (i : Nat) :
    recall (accept a s).now (accept a s).log (i+1) = recall a.now a.log i := by
  simp [accept, recall, inverse]

/-- Independent selection can be made after separation, with different
    checkpoints on the two sides. Neither archive is consumed. -/
def select (a b : Owner) (i j : Nat) : Standard × Standard :=
  (recall a.now a.log i, recall b.now b.log j)

theorem independent (a b : Owner) (s t : Bool) (i j : Nat) :
    select (accept a s) (accept b t) (i+1) (j+1) = select a b i j ∧
    select (accept a s) (accept b t) (i+1) 0 = (recall a.now a.log i, turn b.now t) ∧
    select (accept a s) (accept b t) 0 (j+1) = (turn a.now s, recall b.now b.log j) := by
  unfold select
  rw [rewind_step, rewind_step]
  exact ⟨rfl,rfl,rfl⟩

/-- A personal branch can use an old standard for new decisions.
    The original archive is an immutable input. A branch keeps only the
    prefix ending at the selected checkpoint. -/
def resumeAt (a : Owner) (k : Nat) : Owner :=
  ⟨recall a.now a.log k, a.log.drop k⟩

theorem branch_step (a : Owner) (s : Bool) (k : Nat) :
    resumeAt (accept a s) (k+1) = resumeAt a k := by
  unfold resumeAt
  rw [rewind_step]
  rfl

/-- Even two explicit yes votes cannot override the revived criterion.
    The owner's earlier rejection of label x becomes effective again. -/
theorem restored_veto (a b : Owner) (k : Nat) (s t : Bool) (j : Standard) :
    let r := resumeAt a k
    exchange r b s t (recall a.now a.log k) j true true = (r,b) := by
  apply veto
  right
  right
  left
  simp [resumeAt, approve]

/-- An arbitrary archive alphabet. Even if an encoder can inspect the
    entire path before choosing r, one r must support every later query. -/
def Covers {R : Type} (records : List R) (read : R → Nat → Standard)
    (y : Standard) (n : Nat) : Prop :=
  ∀ bits : List Bool, bits.length = n →
    ∃ r ∈ records, ∀ k, k ≤ n → read r k = recall y bits k

private theorem partitionSize {R : Type} (l : List R) (p : R → Bool) :
    (l.filter p).length + (l.filter (fun r => !(p r))).length = l.length := by
  induction l with
  | nil => rfl
  | cons a l ih =>
    cases e : p a <;> simp [List.filter, e] <;> omega

theorem memory_lower {R : Type} (records : List R) (read : R → Nat → Standard)
    (y : Standard) (n : Nat) (h : Covers records read y n) : 2^n ≤ records.length := by
  induction n generalizing records read y with
  | zero =>
    obtain ⟨_,mem,_⟩ := h [] rfl
    exact List.length_pos_of_mem mem
  | succ n ih =>
    let p := fun r => decide (read r 1 = previous y true)
    have branch (b : Bool) (q : R → Bool)
        (ok : ∀ r, read r 1 = previous y b → q r = true) :
        2^n ≤ (records.filter q).length := by
      apply ih _ (fun r k => read r (k+1)) (previous y b)
      intro bs len
      obtain ⟨r,mem,answers⟩ := h (b :: bs) (by simp [len])
      have first := answers 1 (by omega)
      have head : read r 1 = previous y b := by
        cases bs <;> exact first
      refine ⟨r, List.mem_filter.mpr ⟨mem, ok r head⟩, ?_⟩
      intro k hk
      exact answers (k+1) (by omega)
    have l := branch true p (by intro r e; simp [p, e])
    have r := branch false (fun a => !(p a)) (by
      intro a e
      simp [p, e, Ne.symm (distinct y)])
    rw [Nat.pow_succ]
    have size := partitionSize records p
    omega

def tapes : Nat → List (List Bool)
  | 0 => [[]]
  | n+1 => (tapes n).map (false :: ·) ++ (tapes n).map (true :: ·)

theorem memory_upper (y : Standard) (n : Nat) :
    (tapes n).length = 2^n ∧ Covers (tapes n) (recall y) y n := by
  have mem : ∀ bs : List Bool, bs ∈ tapes bs.length := by
    intro bs
    induction bs with
    | nil => simp [tapes]
    | cons b bs ih => cases b <;> simp [tapes, ih]
  constructor
  · induction n with
    | zero => rfl
    | succ n ih => simp [tapes, ih, Nat.pow_succ, Nat.mul_two]
  · intro bs len
    exact ⟨bs, len ▸ mem bs, fun _ _ => rfl⟩

/-- The origin alone has exactly three possibilities after two or more
    exchanges at each endpoint. Storing it directly attains that bound. -/
theorem any_origin (n : Nat) (y x : Standard) :
    ∃ bs : List Bool, bs.length = n+2 ∧ recall y bs (n+2) = x := by
  induction n generalizing y with
  | zero =>
    have paths : ∀ a b : Standard, ∃ s t, recall a [s,t] 2 = b := by decide
    obtain ⟨s,t,e⟩ := paths y x
    exact ⟨[s,t], rfl, e⟩
  | succ n ih =>
    obtain ⟨bs,len,eq⟩ := ih (previous y false)
    exact ⟨false :: bs, by simp [len], eq⟩

/-- In a restricted interaction each supplies their current verdict on
    question zero. Offer labels are separate from the question discussed. -/
def dialogue (a b : Owner) :=
  (accept a (approve b.now 0), accept b (approve a.now 0))

theorem dialogue_allowed (a b : Owner) :
    ∃ i j, exchange a b (approve b.now 0) (approve a.now 0) i j true true =
      dialogue a b := by
  obtain ⟨i,j,h⟩ := available a b
  exact ⟨i,j,h _ _⟩

/-- Both change 0 → 2 → 0. Freezing either contribution at the original
    verdict changes the other participant's second standard to 1. -/
theorem two_way_feedback (u v : List Bool) :
    let a : Owner := ⟨0,u⟩
    let b : Owner := ⟨0,v⟩
    let p := dialogue a b
    let q := dialogue p.1 p.2
    (p.1.now,p.2.now) = (2,2) ∧ (q.1.now,q.2.now) = (0,0) ∧
    (accept p.1 (approve b.now 0)).now = 1 ∧ (accept p.2 (approve a.now 0)).now = 1 := by
  simp only [dialogue, accept]
  decide

end Transformation

open Transformation
#print axioms influence
#print axioms veto
#print axioms available
#print axioms no_retroactive_rule
#print axioms votes_matter
#print axioms collision_iff
#print axioms early_iff
#print axioms bit_suffices
#print axioms no_record_fails
#print axioms early_needs_three
#print axioms early_suffices
#print axioms swap_gap
#print axioms reachable
#print axioms rewind_step
#print axioms independent
#print axioms memory_lower
#print axioms memory_upper
#print axioms any_origin
#print axioms dialogue_allowed
#print axioms two_way_feedback
#print axioms branch_step
#print axioms restored_veto
