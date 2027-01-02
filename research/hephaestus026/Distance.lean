import Init

namespace Reflexive
abbrev Response := List Bool → Int

def side (f : Response) (b : Bool) : Response := fun s => f (b :: s)
def change (f : Response) : Response := fun s => f (true :: s) - f (false :: s)

-- A response has interaction order at most d if each restriction does
-- and taking the increment in one occasion lowers the allowed order by one.
def Limited : Nat → Nat → Response → Prop
  | 0, _, _ => True
  | n+1, d, f => Limited n d (side f false) ∧ Limited n d (side f true) ∧
    match d with
    | 0 => side f false = side f true
    | k+1 => Limited n k (change f)

def dist : Nat → Response → Response → Nat
  | 0, f, g => if f [] = g [] then 0 else 1
  | n+1, f, g => dist n (side f false) (side g false) + dist n (side f true) (side g true)

-- If precisely one endpoint differs then the increments differ. Two
-- different endpoints may cancel. This inequality allows both possibilities.
theorem edge (n : Nat) (f g : Response) :
    dist n (side f false) (side g false) ≤
      dist n (change f) (change g) + dist n (side f true) (side g true) ∧
    dist n (side f true) (side g true) ≤
      dist n (change f) (change g) + dist n (side f false) (side g false) ∧
    dist n (change f) (change g) ≤ dist (n+1) f g := by
  suffices aux : ∀ a b c d : Response,
      let x := dist n a b
      let y := dist n c d
      let z := dist n (fun s => c s - a s) (fun s => d s - b s)
      x ≤ z + y ∧ y ≤ z + x ∧ z ≤ x + y from
    aux (side f false) (side g false) (side f true) (side g true)
  induction n with
  | zero =>
    intro a b c d
    simp only [dist]
    split <;> split <;> split <;> omega
  | succ n ih =>
    intro a b c d
    have lo := ih (side a false) (side b false) (side c false) (side d false)
    have hi := ih (side a true) (side b true) (side c true) (side d true)
    simp only [dist] at lo hi ⊢
    have expand (x y : Response) (i : Bool) : side (fun s => x s - y s) i =
        (fun s => side x i s - side y i s) := rfl
    simp only [expand] at lo hi ⊢
    omega

theorem gap (n d : Nat) (f g : Response) (hf : Limited n d f) (hg : Limited n d g)
    (ne : 0 < dist n f g) : 2^(n-d) ≤ dist n f g := by
  induction n generalizing d f g with
  | zero => simpa using ne
  | succ n ih =>
    rw [Limited.eq_def] at hf hg
    rw [dist] at ne ⊢
    rcases hf with ⟨fa,fb,fc⟩
    rcases hg with ⟨ga,gb,gc⟩
    by_cases both : 0 < dist n (side f false) (side g false) ∧
                    0 < dist n (side f true) (side g true)
    · have l := ih d _ _ fa ga both.1
      have r := ih d _ _ fb gb both.2
      by_cases le : d ≤ n
      · rw [show n+1-d = n-d+1 by omega, Nat.pow_succ]
        omega
      · rw [show n+1-d = 0 by omega, Nat.pow_zero]
        omega
    · cases d with
      | zero =>
        change side f false = side f true at fc
        change side g false = side g true at gc
        rw [fc, gc] at ne both
        omega
      | succ k =>
        have b := edge n f g
        rw [dist] at b
        have h := ih k (change f) (change g) fc gc (by omega)
        rw [show n+1-(k+1) = n-k by omega]
        omega

theorem triangle (n : Nat) (f g h : Response) :
    dist n f g ≤ dist n f h + dist n g h := by
  induction n generalizing f g h with
  | zero => simp only [dist]; split <;> split <;> split <;> omega
  | succ n ih =>
    rw [dist, dist, dist]
    have l := ih (side f false) (side g false) (side h false)
    have r := ih (side f true) (side g true) (side h true)
    omega

#print axioms edge
#print axioms gap
#print axioms triangle
end Reflexive
