import Std

namespace Imagination
inductive Cmd | a | b | c deriving DecidableEq, Repr
open Cmd
abbrev Word := List Cmd
abbrev S := Fin 5

def step (s : Bool) : Cmd → Bool | a => s | b => !s | c => false
def out (s : Bool) : Cmd → Bool | a => false | b => true | c => s
def bit (w : Word) := w.foldl step false

structure Machine where
  next : S → Cmd → S
  emit : S → Cmd → Bool

-- Reset is 0, by relabeling. Unused states are allowed.
def atW (m : Machine) (w : Word) := w.foldl m.next 0
def ok (m : Machine) (w : Word) (x : Cmd) :=
  m.emit (atW m w) x = out (bit w) x

def basic (m : Machine) := ∀ w : Word, w.length ≤ 4 → ∀ x, ok m w x
def left := [b,c,a,a,a]
def right := [b,a,a,a,a]
def fresh (L R : Bool) (w : Word) :=
  (L = true → w ≠ left) ∧ (R = true → w ≠ right)

-- The extra final C readings used by each upper bound.
def panel (m : Machine) (L R : Bool) :=
  (L = true → ok m left c) ∧ (R = true → ok m (c::right) c) ∧
  ∀ u : Word, u.length = 4 → fresh L R (b::u) → ok m (b::u) c

private theorem sizeAux {α : Type} [DecidableEq α] (xs ys : List α) (nd : xs.Nodup)
    (sub : ∀ i ∈ xs, i ∈ ys) : xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons i xs ih =>
    have mem := sub i (by simp)
    have ne : ys ≠ [] := by intro h; simp [h] at mem
    rw [List.nodup_cons] at nd
    have h := ih (ys.erase i) nd.2 (by
      intro j hj
      have neq : j ≠ i := by intro eq; exact nd.1 (eq ▸ hj)
      rw [List.mem_erase_of_ne neq]
      exact sub j (by simp [hj]))
    rw [List.length_erase_of_mem mem] at h
    have : 0 < ys.length := by cases ys <;> simp_all
    simp only [List.length_cons]
    omega

-- Starting with r distinct states, at most 5-r more steps suffice.
theorem explore (f : S → Cmd → S) (P : S → Prop) (k : Nat)
    (roots : List S) (nd : roots.Nodup) (budget : 5 ≤ roots.length + k)
    (seen : ∀ s ∈ roots, ∀ w : Word, w.length ≤ k → P (w.foldl f s)) :
    ∀ s ∈ roots, ∀ w : Word, P (w.foldl f s) := by
  induction k generalizing roots with
  | _ =>
    by_cases expand : ∃ s ∈ roots, ∃ x, f s x ∉ roots
    · obtain ⟨s, hs, x, hx⟩ := expand
      have nd' := List.nodup_cons.mpr (And.intro hx nd)
      have bound := sizeAux _ [0,1,2,3,4] nd' (fun i _ => (by decide :
        ∀ j : S, j ∈ ([0,1,2,3,4] : List S)) i)
      simp only [List.length_cons, List.length_nil] at bound
      first
      | omega
      | rename_i n ih
        have more := ih (f s x :: roots) nd' (by simp; omega) (by
          intro t ht w hw
          rcases List.mem_cons.mp ht with rfl | h
          · exact seen s hs (x::w) (by simp [hw])
          · exact seen t h w (by omega))
        exact fun t ht => more t (List.mem_cons_of_mem _ ht)
    · intro s hs w
      induction w generalizing s with
      | nil => exact seen s hs [] (by simp)
      | cons x w ih =>
        exact ih (f s x) (Classical.byContradiction (fun no => expand ⟨s, hs, x, no⟩))

def good (m : Machine) (s : S) :=
  ∀ x, m.emit s x = out (m.emit s c) x ∧ m.emit (m.next s x) c = step (m.emit s c) x

theorem localGood (m : Machine) (w : Word) (row : ∀ x, ok m w x)
    (next : ∀ x, ok m (w ++ [x]) c) : good m (atW m w) := by
  have e : m.emit (atW m w) c = bit w := row c
  intro x
  rw [e]
  exact ⟨row x, by simpa [ok, atW, bit, out] using next x⟩

theorem sufficient (m : Machine) (L R : Bool) (old : basic m) (h : panel m L R) :
    ∀ w x, ok m w x := by
  have init : m.emit 0 c = false := old [] (by decide) c
  have on : m.emit (m.next 0 b) c = true := old [b] (by decide) c
  have off : m.emit (m.next 0 c) c = false := old [c] (by decide) c
  have diff : (0 : S) ≠ m.next 0 b := by intro e; rw [← e, init] at on; contradiction
  have near (w : Word) (hw : w.length ≤ 3) : good m (atW m w) :=
    localGood m w (old w (by omega)) (fun x => old _ (by simp; omega) c)
  have allGood (w : Word) : good m (atW m w) := by
    by_cases reset : m.next 0 c = 0
    · apply explore m.next (good m) 3 [0,m.next 0 b] (by simp [diff]) (by simp) _ 0 (by simp) w
      intro s hs u hu
      rcases List.mem_cons.mp hs with rfl | ht
      · exact near u hu
      obtain rfl := List.mem_singleton.mp ht
      change good m (atW m (b::u))
      apply localGood _ _ (old _ (by simp; omega))
      intro x
      by_cases short : u.length < 3
      · exact old _ (by simp; omega) c
      by_cases f : fresh L R (b::(u ++ [x]))
      · exact h.2.2 _ (by simp; omega) f
      unfold fresh at f
      have split : (L = true ∧ b::(u ++ [x]) = left) ∨ (R = true ∧ b::(u ++ [x]) = right) := by
        by_cases l : L = true ∧ b::(u ++ [x]) = left
        · exact Or.inl l
        · right
          exact Classical.byContradiction fun n => f ⟨fun hl eq => l ⟨hl, eq⟩, fun hr eq => n ⟨hr, eq⟩⟩
      rcases split with ⟨l, e⟩ | ⟨r, e⟩
      · change ok m (b::(u ++ [x])) c
        rw [e]
        exact h.1 l
      · change ok m (b::(u ++ [x])) c
        rw [e]
        simpa [ok, atW, bit, step, reset] using h.2.1 r
    · have d : m.next 0 b ≠ m.next 0 c := by intro e; rw [e, off] at on; contradiction
      apply explore m.next (good m) 2 [0,m.next 0 b,m.next 0 c]
        (by simp [diff, Ne.symm reset, d]) (by simp) _ 0 (by simp) w
      intro s hs u hu
      simp only [List.mem_cons, List.not_mem_nil, or_false] at hs
      rcases hs with rfl | rfl | rfl
      · exact near u (by omega)
      · exact near (b::u) (by simp [hu])
      · exact near (c::u) (by simp [hu])
  have invariant (u v : Word) : m.emit (v.foldl m.next (atW m u)) c =
      v.foldl step (m.emit (atW m u) c) := by
    induction v generalizing u with
    | nil => rfl
    | cons x v ih =>
      have e := ih (u ++ [x])
      have j : atW m (u ++ [x]) = m.next (atW m u) x := by simp [atW]
      rw [j, (allGood u x).2] at e
      exact e
  intro w x
  have eq : m.emit (atW m w) c = bit w := by
    have e := invariant [] w
    change m.emit (atW m w) c = w.foldl step (m.emit 0 c) at e
    rw [init] at e
    exact e
  unfold ok
  rw [(allGood w x).1, eq]

-- A concrete five-state opponent for every proposed experiment.
structure Key where
  p : Cmd
  q : Cmd
  r : Cmd
  d : Cmd
  deriving DecidableEq

def Key.word (k : Key) := [b,k.p,k.q,k.r,k.d]
def Key.path (k : Key) := [b,k.p,k.q,k.r]
def colour (k : Key) (s : S) :=
  if s = 0 then false else if s = 1 then true else if s = 2 then step true k.p
  else if s = 3 then step (step true k.p) k.q else bit k.path

def rival (k : Key) : Machine where
  next s x :=
    let normal := step (colour k s) x
    if s = 1 ∧ x = k.p then 2
    else if s = 2 ∧ x = k.q then 3
    else if s = 3 ∧ x = k.r then 4
    else if s = 4 ∧ x = k.d then (if normal then 0 else 1)
    else if normal then 1 else 0
  emit s x := out (colour k s) x

instance (P : Cmd → Prop) [DecidablePred P] : Decidable (∀ x, P x) :=
  decidable_of_iff (P a ∧ P b ∧ P c)
    ⟨fun h x => by cases x; exact h.1; exact h.2.1; exact h.2.2,
     fun h => ⟨h a, h b, h c⟩⟩
instance (P : Key → Prop) [DecidablePred P] : Decidable (∀ x, P x) :=
  decidable_of_iff (∀ p q r d, P ⟨p,q,r,d⟩)
    ⟨fun h k => by cases k; apply h, fun h p q r d => h ⟨p,q,r,d⟩⟩

set_option maxHeartbeats 3000000 in
theorem transition : ∀ (k : Key) (s : S) (x : Cmd),
    colour k ((rival k).next s x) =
      if s = 4 ∧ x = k.d then !(step (colour k s) x) else step (colour k s) x := by
  decide

set_option maxHeartbeats 3000000 in
theorem backwards : ∀ (k : Key) (s : S) (x : Cmd),
    ((rival k).next s x = 4 ↔ s = 3 ∧ x = k.r) ∧
    ((rival k).next s x = 3 ↔ s = 2 ∧ x = k.q) ∧
    ((rival k).next s x = 2 ↔ s = 1 ∧ x = k.p) := by
  decide

@[simp] theorem snoc (m : Machine) (w : Word) (x : Cmd) :
    atW m (w ++ [x]) = m.next (atW m w) x := by simp [atW]

@[elab_as_elim] theorem reverseInd {P : Word → Prop} (w : Word)
    (nil : P []) (push : ∀ v x, P v → P (v ++ [x])) : P w := by
  suffices ∀ v : Word, P v.reverse by simpa using this w.reverse
  intro v
  induction v with
  | nil => exact nil
  | cons x xs ih => rw [List.reverse_cons]; exact push _ _ ih

theorem sameEnd (u v : Word) (x y : Cmd) :
    (u = v ∧ x = y) ↔ u ++ [x] = v ++ [y] := by
  rw [← List.reverse_inj (xs := u ++ [x])]
  simp [and_comm]

theorem distance (k : Key) (w : Word) :
    (w.length ≤ 1 → (atW (rival k) w = 1 ↔ w = [b])) ∧
    (w.length ≤ 2 → (atW (rival k) w = 2 ↔ w = [b,k.p])) ∧
    (w.length ≤ 3 → (atW (rival k) w = 3 ↔ w = [b,k.p,k.q])) ∧
    (w.length ≤ 4 → (atW (rival k) w = 4 ↔ w = k.path)) := by
  induction w using reverseInd with
  | nil => simp [atW, Key.path]
  | push v x ih =>
    rw [snoc]
    have back := backwards k (atW (rival k) v) x
    simp only [List.length_append, List.length_cons, List.length_nil]
    refine ⟨?_, ?_, ?_, ?_⟩
    · intro h
      have e : v = [] := List.eq_nil_of_length_eq_zero (by omega)
      subst v
      cases x <;> simp [atW, rival, colour, step]
    · intro h
      rw [back.2.2, ih.1 (by omega)]
      rw [sameEnd]; rfl
    · intro h
      rw [back.2.1, ih.2.1 (by omega)]
      rw [sameEnd]; rfl
    · intro h
      rw [back.1, ih.2.2.1 (by omega)]
      rw [sameEnd]; rfl


theorem isolatedColour (k : Key) (w : Word) (hw : w.length ≤ 5) :
    colour k (atW (rival k) w) =
      if w = k.word then !(bit w) else bit w := by
  induction w using reverseInd with
  | nil => rfl
  | push v x ih =>
    simp only [List.length_append, List.length_cons, List.length_nil] at hw
    have short : v ≠ k.word := by
      intro e
      rw [e] at hw
      simp [Key.word] at hw
    have prev := ih (by omega)
    rw [if_neg short] at prev
    have test : (v ++ [x] = k.word) ↔ (v = k.path ∧ x = k.d) :=
      (sameEnd v k.path x k.d).symm
    have update : bit (v ++ [x]) = step (bit v) x := by simp [bit]
    rw [snoc, transition, prev, update]
    simp only [test, (distance k v).2.2.2 (by omega)]

theorem isolate (k : Key) (w : Word) (hw : w.length ≤ 5) (x : Cmd) :
    ¬ ok (rival k) w x ↔ w = k.word ∧ x = c := by
  change ¬ (out (colour k (atW (rival k) w)) x = out (bit w) x) ↔ _
  rw [isolatedColour k w hw]
  by_cases e : w = k.word <;> cases x <;> simp [e, out]

-- Repeated As may cycle through distinct states of the same colour.
def steady (k : Key) (s : S) : Nat → Bool
  | 0 => true
  | n+1 => let t := (rival k).next s a
           (colour k t == colour k s) && steady k t n

set_option maxHeartbeats 5000000 in
theorem stays : ∀ (k : Key) (s : S),
    steady k s 5 = true → steady k ((rival k).next s a) 5 = true := by decide

set_option maxHeartbeats 5000000 in
theorem delayedBase : ∀ k : Key,
    (k.word ≠ left → steady k (atW (rival k) [b,c]) 5 = true) ∧
    (k.word ≠ right → steady k (atW (rival k) [c,b]) 5 = true) := by decide

theorem delay (k : Key) (s : S) (h : steady k s 5 = true) (n : Nat) :
    colour k ((List.replicate n a).foldl (rival k).next s) = colour k s := by
  induction n generalizing s with
  | zero => rfl
  | succ n ih =>
    rw [List.replicate_succ, List.foldl_cons, ih _ (stays k s h)]
    exact eq_of_beq (Bool.and_eq_true_iff.mp h).1

def delayed (m : Machine) (u : Word) :=
  ∀ n : Nat, 3 ≤ n → ok m (u ++ List.replicate n a) c

theorem matchesDelays (k : Key) (u : Word) (len : u.length = 2)
    (h : steady k (atW (rival k) u) 5 = true) : delayed (rival k) u := by
  intro n _
  have init : colour k (atW (rival k) u) = bit u := by
    have ne : u ≠ k.word := by intro e; simp [e, Key.word] at len
    rw [isolatedColour k u (by omega), if_neg ne]
  have flat (s : Bool) (j : Nat) : (List.replicate j a).foldl step s = s := by
    induction j with
    | zero => rfl
    | succ j ih => simp [List.replicate_succ, step, ih]
  change colour k (atW (rival k) (u ++ List.replicate n a)) = bit (u ++ List.replicate n a)
  simpa only [atW, bit, List.foldl_append, flat] using
    (delay k _ h n).trans init

-- A test (w,x) sends w followed by x. The earlier outputs are covered
-- by basic because a fresh trial has length at most six.
abbrev Trial := Word × Cmd
def recorded (m : Machine) (u : Word) :=
  (∀ n ∈ ([3,4,8,16,32,64,128,256] : List Nat), ok m (u ++ List.replicate n a) c) ∧
  (∀ n : Nat, n < 256 → ok m (u ++ List.replicate n a) a)

def archive (m : Machine) (L R : Bool) :=
  basic m ∧ (L = true → recorded m [b,c]) ∧ (R = true → recorded m [c,b])

theorem records (k : Key) (u : Word) (h : delayed (rival k) u) :
    recorded (rival k) u := by
  refine ⟨fun n hn => h n ?_, fun _ _ => rfl⟩
  simp at hn
  omega

theorem survives (k : Key) (L R : Bool) (h : fresh L R k.word) :
    archive (rival k) L R := by
  refine ⟨?_, fun l => records k _ (matchesDelays k _ rfl ((delayedBase k).1 (h.1 l))),
    fun r => records k _ (matchesDelays k _ rfl ((delayedBase k).2 (h.2 r)))⟩
  intro w hw x
  exact Classical.byContradiction fun no => by
    have e := ((isolate k w (by omega) x).mp no).1
    simp [e, Key.word] at hw

def complete (L R : Bool) (tests : List Trial) :=
  ∀ m : Machine, archive m L R → (∀ t ∈ tests, ok m t.1 t.2) → ∀ w x, ok m w x

theorem necessary (L R : Bool) (tests : List Trial)
    (short : ∀ t ∈ tests, t.1.length ≤ 5) (done : complete L R tests)
    (k : Key) (h : fresh L R k.word) : (k.word, c) ∈ tests := by
  by_cases inc : (k.word, c) ∈ tests
  · exact inc
  · have fits : ∀ t ∈ tests, ok (rival k) t.1 t.2 := by
      rintro ⟨w,x⟩ hw
      apply Classical.byContradiction
      intro no
      obtain ⟨rfl,rfl⟩ := (isolate k w (short _ hw) x).mp no
      exact inc hw
    exact False.elim (((isolate k k.word (by simp [Key.word]) c).mpr ⟨rfl,rfl⟩)
      (done _ (survives k L R h) fits _ _))

def abc := [a,b,c]
def keys : List Key := abc.flatMap fun p => abc.flatMap fun q =>
  abc.flatMap fun r => abc.map fun d => ⟨p,q,r,d⟩
instance (L R : Bool) (w : Word) : Decidable (fresh L R w) := by unfold fresh; infer_instance
def plan (L R : Bool) : List Trial :=
  (keys.filter fun k => decide (fresh L R k.word)).map fun k => (k.word, c)

theorem member (L R : Bool) (t : Trial) :
    t ∈ plan L R ↔ ∃ k : Key, fresh L R k.word ∧ (k.word,c) = t := by
  have allK : ∀ k : Key, k ∈ keys := by decide
  simp [plan, allK]

theorem enough (L R : Bool) : complete L R (plan L R) := by
  intro m old hits
  apply sufficient m L R old.1
  refine ⟨fun l => (old.2.1 l).1 3 (by decide), fun r => (old.2.2 r).1 4 (by decide), ?_⟩
  intro u len h
  match u with
  | [p,q,r,d] =>
    exact hits (b::[p,q,r,d],c) ((member L R _).mpr ⟨⟨p,q,r,d⟩,h,rfl⟩)
  | [] | [_] | [_,_] | [_,_,_] | _::_::_::_::_::_ => simp at len

def cost (L R : Bool) : Nat := 81 - L.toNat - R.toNat
set_option maxHeartbeats 6000000 in
theorem count : ∀ L R, (plan L R).length = cost L R ∧ (plan L R).Nodup := by decide

theorem optimal (L R : Bool) :
    complete L R (plan L R) ∧ (plan L R).length = cost L R ∧
    (∀ t ∈ plan L R, t.1.length = 5) ∧
    ∀ tests : List Trial, (∀ t ∈ tests, t.1.length ≤ 5) →
      complete L R tests → cost L R ≤ tests.length := by
  refine ⟨enough L R, (count L R).1, ?_, ?_⟩
  · intro t ht
    obtain ⟨k,_,rfl⟩ := (member L R t).mp ht
    rfl
  · intro tests short done
    rw [← (count L R).1]
    apply sizeAux _ _ (count L R).2
    intro t ht
    obtain ⟨k,f,rfl⟩ := (member L R t).mp ht
    exact necessary L R tests short done k f

end Imagination
