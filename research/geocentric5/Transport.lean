import Std
namespace Transport

abbrev Site := Fin 3
abbrev World := Fin 4

def hot (w : World) (s : Site) : Bool :=
  if s == 0 then w == 2 || w == 3 else if s == 1 then w == 1 else w == 3

structure Tree where
  root : Site
  cold : Site
  warm : Site
  deriving DecidableEq, Repr

def branch (p : Tree) (y : Bool) := if y then p.warm else p.cold
def good : Tree := ⟨0,1,2⟩
def wrong : Tree := ⟨0,2,1⟩
def record (p : Tree) (w : World) :=
  let y := hot w p.root
  (y, hot w (branch p y))

def separates (f : World → Bool × Bool) := ∀ u v, f u = f v → u = v

theorem physical (p : Tree) : separates (record p) ↔ p = good := by
  have exhaustive : ∀ a b c : Site,
      (∀ u v : World, record ⟨a,b,c⟩ u = record ⟨a,b,c⟩ v → u = v) ↔
      (⟨a,b,c⟩ : Tree) = good := by decide
  exact exhaustive p.root p.cold p.warm

/-- The visible labels are bijective. Each binary sensor may have its own
    polarity. Row and column order have no semantic role after lookup by name. -/
structure View where
  name : Site → Site
  site : Site → Site
  undoSite : ∀ s, site (name s) = s
  redoSite : ∀ s, name (site s) = s
  label : World → World
  world : World → World
  undoWorld : ∀ w, world (label w) = w
  redoWorld : ∀ w, label (world w) = w
  mask : Site → Bool

def invert (v : View) (s : Site) (y : Bool) := y ^^ v.mask s
theorem twice (v : View) (s : Site) (y : Bool) : invert v s (invert v s y) = y := by
  unfold invert
  cases y <;> cases v.mask s <;> rfl

def sensor (v : View) (w : World) (s : Site) :=
  invert v (v.site s) (hot (v.world w) (v.site s))

def visible (v : View) (t : Tree) (w : World) :=
  let y := sensor v w t.root
  (y, sensor v w (branch t y))

/-- Convert a policy on public labels to physical coordinates. -/
def pull (v : View) (t : Tree) : Tree :=
  ⟨v.site t.root,
   v.site (branch t (invert v (v.site t.root) false)),
   v.site (branch t (invert v (v.site t.root) true))⟩

def push (v : View) (p : Tree) : Tree :=
  ⟨v.name p.root, v.name (branch p (invert v p.root false)),
   v.name (branch p (invert v p.root true))⟩

theorem roundtrip (v : View) (p : Tree) : pull v (push v p) = p := by
  unfold pull push branch invert
  simp only [v.undoSite]
  cases v.mask p.root <;> simp [v.undoSite]

/-- The polarity of the second reading depends on the branch reached. -/
def encode (v : View) (p : Tree) (z : Bool × Bool) :=
  (invert v p.root z.1, invert v (branch p z.1) z.2)

theorem faithful (v : View) (p : Tree) (x y : Bool × Bool) :
    encode v p x = encode v p y ↔ x = y := by
  refine ⟨fun h => ?_, fun h => congrArg _ h⟩
  have h₁ : x.1 = y.1 := by
    have hh := congrArg (fun z => invert v p.root z.1) h
    simpa only [encode, twice] using hh
  have h₂ : invert v (branch p x.1) x.2 = invert v (branch p y.1) y.2 :=
    congrArg Prod.snd h
  rw [h₁] at h₂
  exact Prod.ext h₁ (by simpa only [twice] using congrArg (invert v (branch p y.1)) h₂)

theorem execute (v : View) (t : Tree) (w : World) :
    visible v t w = encode v (pull v t) (record (pull v t) (v.world w)) := by
  have step (y : Bool) : branch (pull v t) y =
      v.site (branch t (invert v (v.site t.root) y)) := by cases y <;> rfl
  simp only [visible, sensor, encode, record, step]
  rfl

theorem invariant (v : View) (t : Tree) :
    separates (visible v t) ↔ pull v t = good := by
  rw [← physical]
  constructor
  · intro h a b eq
    have same : v.label a = v.label b := h _ _ (by
      rw [execute, execute, v.undoWorld, v.undoWorld, eq])
    simpa only [v.undoWorld] using congrArg v.world same
  · intro h a b eq
    rw [execute, execute, faithful] at eq
    simpa only [v.redoWorld] using congrArg v.label (h _ _ eq)

theorem transfer (v : View) : separates (visible v (push v good)) := by
  rw [invariant, roundtrip]

theorem consistent_failure (v : View) :
    pull v (push v wrong) = wrong ∧ ¬ separates (visible v (push v wrong)) := by
  rw [invariant, roundtrip]
  decide

/-- On the crossed grid a fixed column begins at physical site p and
    rotates forward with k. A fixed word begins at q and rotates back with n.
    Each shortcut gets three openings right. They agree in only three cells
    and are jointly right in exactly one. -/
def gridCount (test : Site → Site → Bool) : Nat :=
  let sites : List Site := [0,1,2]
  (sites.flatMap fun n => sites.filter (test n)).length

theorem matched_shortcuts : ∀ p q : Site,
    gridCount (fun _ k => p+k == 0) = 3 ∧
    gridCount (fun n _ => q-n == 0) = 3 ∧
    gridCount (fun n k => p+k == q-n) = 3 ∧
    gridCount (fun n k => p+k == 0 && q-n == 0) = 1 := by decide

#print axioms matched_shortcuts
#print axioms physical
#print axioms roundtrip
#print axioms faithful
#print axioms execute
#print axioms invariant
#print axioms transfer
#print axioms consistent_failure
end Transport
