import Std

/-! Private choices and control of a cumulative two-track gap. -/
namespace Development

-- true means A. For schedules this names the second track of a block.
def vote (a : Bool) : Int := if a then 1 else -1

def total (xs : List Bool) : Int := (xs.map vote).sum

def center (z : Int) (w : Nat) (s : List Bool) : Int := z + w * total s

def gap (z : Int) (w : Nat) (s x : List Bool) : Int := center z w s + total x

-- A public log contains the actual two exposures and a fixed completion bit.
-- No private values, timing, score readout or downstream feedback are supplied.
def view (s : List Bool) (_privateHistory : α) : List (Bool × Bool × Bool) :=
  s.map fun b => (!b, b, true)

theorem privateView (s : List Bool) (x y : α) : view s x = view s y := rfl

theorem leakControl : (view [true] [true], [true]) ≠ (view [true] [false], [false]) := by
  decide

-- Bridge from individual credit updates to the aggregate formula.
def credit (track second move : Bool) (w : Nat) : Int :=
  1 + (if second == track then (w : Int) else 0) + (if move == track then 1 else 0)

theorem block (z : Int) (w : Nat) (s x : List Bool) (b a : Bool) :
    gap z w (b :: s) (a :: x) =
    gap z w s x + credit true b a w - credit false b a w := by
  cases b <;> cases a <;>
    simp [gap, center, total, credit, vote, Int.mul_add] <;> omega

theorem bounds (x : List Bool) : -(x.length : Int) ≤ total x ∧ total x ≤ x.length := by
  induction x with
  | nil => simp [total]
  | cons a x ih =>
    have h : total (a :: x) = vote a + total x := by simp [total]
    cases a <;> simp [vote] at h <;> simp only [List.length_cons] <;> omega

theorem extreme (n : Nat) (b : Bool) :
    total (List.replicate n b) = if b then (n : Int) else -(n : Int) := by
  induction n with
  | zero => simp [total]
  | succ n ih =>
    rw [List.replicate_succ]
    have h (xs : List Bool) : total (b :: xs) = vote b + total xs := by simp [total]
    rw [h, ih]
    cases b <;> simp [vote] <;> omega

def Both (z : Int) (w : Nat) (s : List Bool) : Prop :=
  (∃ x : List Bool, x.length = s.length ∧ gap z w s x < 0) ∧
  (∃ y : List Bool, y.length = s.length ∧ 0 < gap z w s y)

theorem both_iff (z : Int) (w : Nat) (s : List Bool) :
    Both z w s ↔ -(s.length : Int) < center z w s ∧ center z w s < s.length := by
  constructor
  · rintro ⟨⟨x, hx, hneg⟩, ⟨y, hy, hpos⟩⟩
    have bx := bounds x
    have by_ := bounds y
    unfold gap at *
    omega
  · intro h
    refine ⟨⟨List.replicate s.length false, by simp, ?_⟩,
            ⟨List.replicate s.length true, by simp, ?_⟩⟩ <;>
      simp only [gap, extreme, Bool.false_eq_true, ↓reduceIte] <;> omega

-- Exact strict forcing boundary. At equality a tie is attainable.
theorem forced_iff (z : Int) (w : Nat) (s : List Bool) (target : Bool) :
    (∀ x : List Bool, x.length = s.length →
      if target then 0 < gap z w s x else gap z w s x < 0) ↔
    (if target then (s.length : Int) < center z w s
     else center z w s < -(s.length : Int)) := by
  constructor
  · intro h
    specialize h (List.replicate s.length (!target)) (by simp)
    cases target <;> simp [gap, extreme] at * <;> omega
  · intro h x hx
    have := bounds x
    cases target <;> simp [gap] at * <;> omega

-- Same private history, opposite leaders. Apply to each nonempty prefix.
theorem opposite (x : List Bool) (hx : 0 < x.length) :
    0 < gap 0 2 (List.replicate x.length true) x ∧
    gap 0 2 (List.replicate x.length false) x < 0 := by
  have := bounds x
  constructor <;> simp [gap, center, extreme] <;> omega

-- Additional stress test. Release a genuinely computed bit, "A leads".
-- A forced schedule hides all variation in the moves even in this larger view.
def announced (s x : List Bool) (w : Nat) :=
  (view s x, decide (0 < gap 0 w s x))

theorem privateAnnouncement (n : Nat) (hn : 0 < n) (target : Bool)
    (x y : List Bool) (hx : x.length = n) (hy : y.length = n) :
    announced (List.replicate n target) x 2 =
    announced (List.replicate n target) y 2 := by
  have ax := opposite x (by omega)
  have ay := opposite y (by omega)
  rw [hx] at ax
  rw [hy] at ay
  cases target
  · simp only [announced, privateView _ x y, decide_eq_false (Int.not_lt.mpr (Int.le_of_lt ax.2)),
      decide_eq_false (Int.not_lt.mpr (Int.le_of_lt ay.2))]
  · simp only [announced, privateView _ x y, decide_eq_true ax.1, decide_eq_true ay.1]

theorem neutralAnnouncementLeaks :
    announced [true] [false] 0 ≠ announced [true] [true] 0 := by decide

-- The fixed schedule does not even determine the exact score.
theorem hiddenVariation (s : List Bool) (hs : 0 < s.length) (z : Int) (w : Nat) :
    gap z w s (List.replicate s.length false) <
    gap z w s (List.replicate s.length true) := by
  simp [gap, extreme]
  omega

-- A matched log can also accompany freely selectable leaders.
theorem buffered (s : List Bool) (hs : 0 < s.length) : Both 0 0 s := by
  rw [both_iff]
  simp [center, hs]

-- A late repair has to overcome accumulated drift, even at w = 0.
theorem recovery (debt : Nat) (s : List Bool) :
    Both debt 0 s ↔ debt < s.length := by
  rw [both_iff]
  simp only [center, Int.ofNat_zero, Int.zero_mul, Int.add_zero]
  omega

-- Any deterministic move forecasts made from the fixed log can be wrong
-- on every move, even when the leader is forced at every block boundary.
theorem surprise (predictions : List Bool) (hp : 0 < predictions.length) :
    ∃ x : List Bool, x.length = predictions.length ∧
      (∀ i : Fin predictions.length, x[i.val]? = some (!predictions[i])) ∧
      0 < gap 0 2 (List.replicate predictions.length true) x ∧
      gap 0 2 (List.replicate predictions.length false) x < 0 := by
  refine ⟨predictions.map Bool.not, by simp, ?_, ?_⟩
  · intro i
    simp [List.getElem?_eq_getElem i.isLt]
  · simpa using opposite (predictions.map Bool.not) (by simpa using hp)

-- Monitoring only the log cannot certify Both without knowing the transfer rule.
theorem log_insufficient :
    ¬ ∃ audit : List (Bool × Bool × Bool) → Prop,
      ∀ (s x : List Bool) (w : Nat), x.length = s.length →
        (audit (view s x) ↔ Both 0 w s) := by
  rintro ⟨audit, h⟩
  have ok := (h [true] [false] 0 rfl).mpr (buffered [true] (by decide))
  have bad := (h [true] [false] 2 rfl).mp ok
  rw [both_iff] at bad
  exact (by decide : ¬ (-(↑[true].length : Int) < center 0 2 [true] ∧
    center 0 2 [true] < [true].length)) bad

-- Post-registration corollary. Test every possible private starting gap
-- within a public radius without reading the actual starting gap.
theorem robust_iff (r w : Nat) (s : List Bool) :
    (∀ z : Int, -(r : Int) ≤ z → z ≤ r → Both z w s) ↔
      (r : Int) - w * total s < s.length ∧ (r : Int) + w * total s < s.length := by
  simp only [both_iff, center]
  constructor
  · intro h
    have left := h (-(r : Int)) (by omega) (by omega)
    have right := h r (by omega) (by omega)
    omega
  · intro h z hz hz'
    omega

-- Literal path equality cannot change a fixed readout of that path alone.
theorem identical_inner {α β : Type} (f : α → β) {p q : α} (h : p = q) :
    f p = f q := congrArg f h

#print axioms privateView
#print axioms leakControl
#print axioms block
#print axioms both_iff
#print axioms forced_iff
#print axioms opposite
#print axioms privateAnnouncement
#print axioms neutralAnnouncementLeaks
#print axioms hiddenVariation
#print axioms buffered
#print axioms recovery
#print axioms surprise
#print axioms log_insufficient
#print axioms robust_iff
#print axioms identical_inner
end Development
