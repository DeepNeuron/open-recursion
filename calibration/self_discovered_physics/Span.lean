import Std

namespace Cave

abbrev Row := List Int

def dot : Row → Row → Int
  | x :: xs, y :: ys => x * y + dot xs ys
  | _, _ => 0

def mix (k : Int) : Row → Row → Row
  | [], ys => ys
  | x :: xs, [] => k*x :: mix k xs []
  | x :: xs, y :: ys => (k*x + y) :: mix k xs ys

theorem dot_mix (k : Int) (a b c : Row) :
    dot (mix k a b) c = k * dot a c + dot b c := by
  induction a generalizing b c with
  | nil => simp [mix, dot]
  | cons x xs ih =>
    cases b <;> cases c <;>
      simp [mix, dot, ih, Int.mul_add, Int.add_mul, Int.mul_assoc] <;> ac_rfl

def combo : Row → List Row → Row
  | w :: ws, a :: as => mix w a (combo ws as)
  | _, _ => []

def fits (rows : List Row) (c : Row) := ∀ r ∈ rows, dot r c = 0

theorem combo_zero (w : Row) (rs : List Row) (c : Row) (h : fits rs c) :
    dot (combo w rs) c = 0 := by
  induction w generalizing rs with
  | nil => simp [combo, dot]
  | cons x xs ih =>
    cases rs with
    | nil => simp [combo, dot]
    | cons a as =>
      rw [combo, dot_mix, h a (by simp), ih as (fun r hr => h r (by simp [hr]))]
      simp

/-- A nonzero integer multiple of each requested constraint is a row combination. -/
def cert : List Row → List Row → List (Int × Row) → Bool
  | _, [], [] => true
  | rs, g :: gs, (k,w) :: ws =>
    k != 0 && combo w rs == mix k g [] && cert rs gs ws
  | _, _, _ => false

theorem sound (rs gs : List Row) (ws : List (Int × Row))
    (ok : cert rs gs ws = true) (c : Row) (h : fits rs c) : fits gs c := by
  induction gs generalizing ws with
  | nil => simp [fits]
  | cons g gs ih =>
    cases ws with
    | nil => simp [cert] at ok
    | cons pair ws =>
      obtain ⟨k,w⟩ := pair
      simp [cert] at ok
      obtain ⟨⟨nz, eq⟩, rest⟩ := ok
      intro r hr
      rcases List.mem_cons.mp hr with rfl | hr
      · have z := combo_zero w rs c h
        rw [eq, dot_mix] at z
        simp [dot, nz] at z
        exact (Int.mul_eq_zero.mp z).resolve_left nz
      · exact ih ws rest r hr

def basis (n i : Nat) : Row := (List.range n).map fun j => if i = j then 1 else 0

/-- Cross-products against a designated pivot coefficient. -/
def constraints (v : Row) (p : Nat) : List Row :=
  ((List.range v.length).erase p).map fun i =>
    mix (v[p]?.getD 0) (basis v.length i)
      (mix (-(v[i]?.getD 0)) (basis v.length p) [])

def identifies (rs : List Row) (v : Row) (p : Nat) : Prop :=
  v[p]?.getD 0 ≠ 0 ∧ fits rs v ∧ ∀ c, fits rs c → fits (constraints v p) c

theorem identify (rs : List Row) (v : Row) (p : Nat) (ws : List (Int × Row))
    (nz : v[p]?.getD 0 ≠ 0) (yes : rs.all (fun r => dot r v == 0) = true)
    (ok : cert rs (constraints v p) ws = true) : identifies rs v p := by
  refine ⟨nz, ?_, sound _ _ ws ok⟩
  intro r hr
  exact eq_of_beq (List.all_eq_true.mp yes r hr)

end Cave
