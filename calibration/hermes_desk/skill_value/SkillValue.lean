import Std

/-! Two matched arms. No stochastic independence or model claim is needed. -/
namespace SkillValue

def gain (skill base : Bool) : Nat := (skill && !base).toNat

theorem paired (s b : Bool) :
    s.toNat + gain b s = b.toNat + gain s b := by
  cases s <;> cases b <;> decide

theorem balance (xs : List (Bool × Bool)) :
    (xs.map (fun x => x.1.toNat)).sum + (xs.map (fun x => gain x.2 x.1)).sum =
    (xs.map (fun x => x.2.toNat)).sum + (xs.map (fun x => gain x.1 x.2)).sum := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    simp only [List.map_cons, List.sum_cons]
    have h := paired x.1 x.2
    omega

/-- With opposite keys, a stable valid answer is correct exactly once. -/
theorem hidden (a key : Bool) :
    (a == key).toNat + (a == !key).toNat = 1 := by
  cases a <;> cases key <;> decide

/-- For two valid answers, accuracy above half is entirely due to
    correct reversals outnumbering backwards reversals. -/
theorem reversal (a b key : Bool) :
    (a == key).toNat + (b == !key).toNat + (a != key && b == key).toNat =
    1 + (a == key && b != key).toNat := by
  cases a <;> cases b <;> cases key <;> decide

end SkillValue
