import Handoff

namespace Inheritance
abbrev Site := Fin 5
abbrev Grid := Site × Site
def nextSite (x : Site) : Site := x + 1
def adj (x y : Site) : Bool := nextSite x == y || nextSite y == x
def allowed (w : Bool) (x c : Site) : Bool :=
  x == c || x == nextSite c || (w && c == nextSite x)
def tray (x c : Site) := x != c
def ok (w : Bool) (t c : Grid) : Prop :=
  allowed w t.1 c.1 ∧ allowed w t.2 c.2
def act (t c : Grid) := (tray t.1 c.1, tray t.2 c.2)
def overlap (w : Bool) (x y : Site) := w || x == y || adj x y

set_option maxRecDepth 4096
set_option maxHeartbeats 2000000

private theorem pushEx {p : Site → Prop} : (∃ i, p i) ↔ ¬ ∀ i, ¬ p i := by
  constructor
  · rintro ⟨i,h⟩ n; exact n i h
  · intro h; exact Classical.byContradiction fun n => h (fun i q => n ⟨i,q⟩)

theorem coexist : ∀ (w : Bool) (x y : Site),
    overlap w x y = true ↔ ∃ c, allowed w x c = true ∧ allowed w y c = true := by
  simp only [pushEx]
  intro w; cases w <;> decide

theorem separation : ∀ (w : Bool) (x y : Site),
    adj x y = true ↔ ∃ c, allowed w x c = true ∧ allowed w y c = true ∧
      tray x c ≠ tray y c := by
  simp only [pushEx]
  intro w; cases w <;> decide

def clash (w : Bool) (x y : Grid) : Bool :=
  (adj x.1 y.1 && overlap w x.2 y.2) || (adj x.2 y.2 && overlap w x.1 y.1)

theorem conflict (w : Bool) (x y : Grid) :
    clash w x y = true ↔ ∃ c, ok w x c ∧ ok w y c ∧ act x c ≠ act y c := by
  simp only [clash, Bool.or_eq_true, Bool.and_eq_true]
  constructor
  · rintro (⟨a,b⟩|⟨a,b⟩)
    · obtain ⟨i,p,q,n⟩ := (separation w _ _).mp a
      obtain ⟨j,r,s⟩ := (coexist w _ _).mp b
      exact ⟨(i,j),⟨p,r⟩,⟨q,s⟩,fun e => n (congrArg Prod.fst e)⟩
    · obtain ⟨j,r,s,n⟩ := (separation w _ _).mp a
      obtain ⟨i,p,q⟩ := (coexist w _ _).mp b
      exact ⟨(i,j),⟨p,r⟩,⟨q,s⟩,fun e => n (congrArg Prod.snd e)⟩
  · rintro ⟨c,⟨p,r⟩,⟨q,s⟩,ne⟩
    by_cases eq : tray x.1 c.1 = tray y.1 c.1
    · exact Or.inr ⟨(separation w _ _).mpr ⟨_,r,s,fun e => ne (Prod.ext eq e)⟩,
        (coexist w _ _).mpr ⟨_,p,q⟩⟩
    · exact Or.inl ⟨(separation w _ _).mpr ⟨_,p,q,eq⟩,
        (coexist w _ _).mpr ⟨_,r,s⟩⟩

theorem criterion {M : Type} (w : Bool) (f : Grid → M) :
    Sound (ok w) act f ↔ ∀ x y, clash w x y = true → f x ≠ f y := by
  constructor
  · intro valid x y h eq
    obtain ⟨c,a,b,d⟩ := (conflict w x y).mp h
    exact d (valid x y c eq a b)
  · intro g x y c eq a b
    exact Classical.byContradiction fun n => g x y ((conflict w x y).mpr ⟨c,a,b,n⟩) eq

def narrow (t : Grid) : Fin 5 := t.1 + 2 * t.2
def wide (t : Grid) : Fin 8 :=
  let a : Array (Array (Fin 8)) := #[#[0,1,0,1,2],#[3,4,3,4,5],#[0,1,0,1,6],
    #[3,4,2,4,2],#[7,6,5,7,5]]
  a[t.1.val]![t.2.val]!

theorem narrow_valid : Sound (ok false) act narrow := by
  rw [criterion]
  have check : ∀ i j k l : Site, clash false (i,j) (k,l) = true →
      narrow (i,j) ≠ narrow (k,l) := by decide
  exact fun x y => check x.1 x.2 y.1 y.2

theorem wide_valid : Sound (ok true) act wide := by
  rw [criterion]
  have check : ∀ i j k l : Site, clash true (i,j) (k,l) = true →
      wide (i,j) ≠ wide (k,l) := by decide
  exact fun x y => check x.1 x.2 y.1 y.2

theorem ambiguous :
    ok true (0,0) (1,1) ∧ ok true (2,2) (1,1) ∧
    wide (0,0) = wide (2,2) ∧ act (0,0) (1,1) = act (2,2) (1,1) := by
  unfold ok
  decide

theorem shift : ¬ Sound (ok true) act narrow := by
  intro h
  exact (criterion true narrow).mp h (0,0) (1,2) (by decide) (by decide)

end Inheritance
