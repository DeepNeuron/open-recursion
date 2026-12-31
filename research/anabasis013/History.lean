import Discovery
namespace Revision

variable {V : Type} [DecidableEq V]

-- The language starts with reset and the individual slot signals. Its
-- only constructor applies the inferred truth table pointwise.
inductive Generated (j : Bool) : ((V → Bool) → Bool) → Prop
  | zero : Generated j (fun _ => false)
  | slot (i : V) : Generated j (fun x => x i)
  | join {f g} : Generated j f → Generated j g →
      Generated j (fun x => apply (found j) (f x) (g x))

def fold (j : Bool) : List V → (V → Bool) → Bool
  | [], _ => false
  | i::is, x => apply (found j) (x i) (fold j is x)

omit [DecidableEq V] in
theorem express (j : Bool) (is : List V) : Generated j (fold j is) := by
  induction is with
  | nil => exact .zero
  | cons i _ ih => exact .join (.slot i) ih

def single (i : V) := fun v => decide (v = i)

theorem inactive (j : Bool) (i : V) (is : List V) (h : i ∉ is) :
    fold j is (single i) = false := by
  induction is with
  | nil => rfl
  | cons a as ih =>
    simp only [List.mem_cons, not_or] at h
    simp [fold, single, Ne.symm h.1, apply, found, show fold j as (single i) = false from ih h.2]

theorem isolated (j : Bool) (i : V) (is : List V) (h : is.Nodup) :
    fold j is (single i) = true ↔ i ∈ is := by
  induction is with
  | nil => simp [fold]
  | cons a as ih =>
    rw [List.nodup_cons] at h
    by_cases e : i = a
    · subst a
      rw [fold, inactive j i as h.1]
      simp [single,apply,found]
    · have lo (b : Bool) : apply (found j) false b = b := by cases b <;> rfl
      have off : single i a = false := by simp [single, Ne.symm e]
      rw [fold, off, lo, ih h.2, List.mem_cons]
      simp [e]

theorem separate (j : Bool) (xs ys : List V) (hx : xs.Nodup) (hy : ys.Nodup)
    (same : ∀ i, fold j xs (single i) = fold j ys (single i)) :
    ∀ i, i ∈ xs ↔ i ∈ ys := by
  intro i
  rw [← isolated j i xs hx, ← isolated j i ys hy, same]

-- A pulse at i also activates the listed later slots. For parity,
-- knowing how all of those contribute leaves exactly one unknown bit.
def parity (d : V → Bool) : List V → Bool
  | [] => false
  | i::is => apply (found false) (d i) (parity d is)

omit [DecidableEq V] in
theorem parityCongr (d e : V → Bool) (xs : List V)
    (agree : ∀ x ∈ xs, d x = e x) : parity d xs = parity e xs := by
  induction xs with
  | nil => rfl
  | cons a as ih =>
    rw [parity, parity, agree a (by simp), ih (fun x h => agree x (by simp [h]))]

omit [DecidableEq V] in
theorem recoverParity (later : V → List V)
    (wf : WellFounded (fun y x => y ∈ later x)) (d e : V → Bool)
    (same : ∀ x, parity d (x::later x) = parity e (x::later x)) :
    d = e := by
  funext x
  induction x using wf.induction with
  | h x ih =>
    have p := same x
    rw [parity, parity, parityCongr d e (later x) ih, cancellation, cancellation] at p
    cases q : parity e (later x) <;> cases a : d x <;> cases b : e x <;>
      simp [q,a,b] at p ⊢

-- Two ordinary archives. In the second, pulsing A also activates B.
-- Both give the narrow verdict B. A direct A input is then masked.
def record (linked : Bool) (f : Response) :=
  [f true linked false, f false true false, f false false true]

def fits (linked : Bool) (f : Response) :=
  record linked f == record linked (atom .b)

theorem oldVerdict (linked : Bool) (x : Atom) :
    fits linked (atom x) = true ↔ x = .b := by
  cases linked <;> cases x <;> decide

theorem shortcut (linked : Bool) :
    fits linked (term (found true) .a .b) = linked := by cases linked <;> decide

theorem lossy (reopen : Atom → Bool) :
    ¬ ∀ linked, reopen .b = fits linked (term (found true) .a .b) := by
  intro h
  simp only [shortcut] at h
  exact Bool.false_ne_true ((h false).symm.trans (h true))

end Revision
