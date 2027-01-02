import Hull

namespace Unknown

/-- A draw from one of the old laws, held for four bits. The existence
    of a lottery matching the product of two target pairs can be tested
    on a 4 by 4 table. Row masses are scaled by n and old rows by 16. -/
def coord (a b c d : Nat) (i : Fin 4) : Nat :=
  match i with
  | 0 => a
  | 1 => b
  | 2 => c
  | 3 => d

def heldTable (a b c d x y z : Nat) :=
  let n := a+b+c+d
  ∀ i j : Fin 4,
    256 * (coord a b c d i * coord a b c d j) =
    n * (x * (coord 9 3 3 1 i * coord 9 3 3 1 j) +
         y * (coord 4 4 4 4 i * coord 4 4 4 4 j) +
         z * (coord 1 3 3 9 i * coord 1 3 3 9 j))

private theorem support (x y z : Nat) (zero : x*y+x*z+y*z = 0) :
    (y = 0 ∧ z = 0) ∨ (x = 0 ∧ z = 0) ∨ (x = 0 ∧ y = 0) := by
  have xy := Nat.mul_eq_zero.mp (show x*y = 0 by omega)
  have xz := Nat.mul_eq_zero.mp (show x*z = 0 by omega)
  have yz := Nat.mul_eq_zero.mp (show y*z = 0 by omega)
  omega

/-- Marginals are included explicitly, as any matching joint law must
    also match the distribution of the first pair. -/
def Held (a b c d : Nat) :=
  ∃ x y z : Nat, x+y+z = a+b+c+d ∧
    16*a = 9*x+4*y+z ∧ 16*b = 3*x+4*y+3*z ∧
    16*c = 3*x+4*y+3*z ∧ 16*d = x+4*y+9*z ∧
    heldTable a b c d x y z

theorem equal_words (a b c d x y z : Nat) (tab : heldTable a b c d x y z) :
    a*d = b*b := by
  have h1 := tab 0 3
  have h2 := tab 1 1
  change 256 * (a*d) = (a+b+c+d) * (x*9 + y*16 + z*9) at h1
  change 256 * (b*b) = (a+b+c+d) * (x*9 + y*16 + z*9) at h2
  omega

theorem held_requires_pure (a b c d : Nat) (p : Held a b c d) :
    (16*a = 9*(a+b+c+d) ∧ 16*b = 3*(a+b+c+d) ∧
      16*c = 3*(a+b+c+d) ∧ 16*d = a+b+c+d) ∨
    (a = b ∧ b = c ∧ c = d) ∨
    (16*a = a+b+c+d ∧ 16*b = 3*(a+b+c+d) ∧
      16*c = 3*(a+b+c+d) ∧ 16*d = 9*(a+b+c+d)) := by
  obtain ⟨x,y,z,h,ha,hb,hc,hd,tab⟩ := p
  have equal := equal_words a b c d x y z tab
  have zero : x*y+x*z+y*z = 0 := by
    by_cases hpos : 0 < x*y+x*z+y*z
    · have := positive_contrast a b d x y z ha hb hd hpos
      omega
    · omega
  clear tab equal
  rcases support x y z zero with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
  · left
    rw [← h, ha, hb, hc, hd]
    simp
  · right
    left
    simp at ha hb hc hd
    omega
  · right
    right
    rw [← h, ha, hb, hc, hd]
    simp

theorem target_not_held : ¬ Held 5 3 3 5 := by
  intro h
  have := held_requires_pure 5 3 3 5 h
  omega

/-- Number of alarms among the equally likely words under fair bits.
    Early stops are represented by accepting all continuations. -/
def alarmCount : Nat → (List Bool → Bool) → Nat
  | 0, test => if test [] then 1 else 0
  | n+1, test => alarmCount n (fun w => test (false :: w)) +
                 alarmCount n (fun w => test (true :: w))

theorem no_zero_error (word : List Bool) (test : List Bool → Bool)
    (alarm : test word = true) : 0 < alarmCount word.length test := by
  induction word generalizing test with
  | nil => simp [alarmCount, alarm]
  | cons b w ih =>
    rw [List.length_cons, alarmCount]
    cases b
    · have := ih (fun v => test (false :: v)) alarm
      omega
    · have := ih (fun v => test (true :: v)) alarm
      omega

#print axioms equal_words
#print axioms held_requires_pure
#print axioms target_not_held
#print axioms no_zero_error
end Unknown
