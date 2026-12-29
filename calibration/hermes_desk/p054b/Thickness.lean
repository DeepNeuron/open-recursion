import Init

namespace Thickness

-- A signed record either stores its own bit or reads the root.
inductive Record where
  | live
  | snapshot
  deriving DecidableEq

-- For a changed root, each snapshot must be rewritten. Live records
-- read the new value automatically. One Boolean per record marks a write.
def coherent : List Record → List Bool → Prop
  | [], [] => True
  | r :: rs, b :: bs => (r = .snapshot → b = true) ∧ coherent rs bs
  | _, _ => False

theorem necessary (rs : List Record) (writes : List Bool) (h : coherent rs writes) :
    1 + rs.count .snapshot ≤ 1 + writes.count true := by
  induction rs generalizing writes with
  | nil => simp
  | cons r rs ih =>
    cases writes with
    | nil => simp [coherent] at h
    | cons b bs =>
      simp only [coherent] at h
      have k := ih bs h.2
      cases r <;> cases b <;> simp [List.count_cons] at h ⊢ <;> omega

def plan (rs : List Record) := rs.map (· == .snapshot)

theorem attainable (rs : List Record) :
    coherent rs (plan rs) ∧ (plan rs).count true = rs.count .snapshot := by
  induction rs with
  | nil => simp [coherent,plan]
  | cons r rs ih =>
    cases r <;> simp [plan,coherent,List.count_cons] at ih ⊢ <;> exact ih

theorem sameThickness (n : Nat) :
    1 + (plan (List.replicate n .snapshot)).count true = 1+n ∧
    1 + (plan (List.replicate n .live)).count true = 1 := by
  simp [fun rs => (attainable rs).2, List.count_replicate]

-- Current Y is representable on current inputs. Previous Y is not.
theorem revision : ∃ f : Bool → Bool → Bool, ∀ x y : Bool, f x y = y :=
  ⟨fun _ y => y, by intros; rfl⟩

theorem expansion : ¬ ∃ f : Bool → Bool → Bool, ∀ x y lag : Bool, f x y = lag := by
  rintro ⟨f,h⟩
  have hf := h false false false
  have ht := h false false true
  simp [hf] at ht

def truth (family code : Nat) (i : Nat) : Bool :=
  if code == 0 then i/4 % 2 == 1
  else if family == 0 then i/2 % 2 == 1 else i%2 == 1

def cost (f gold rule : Nat) :=
  ((List.range 8).filter fun i => truth f gold i != truth f rule i).length

theorem balanced :
    ((List.range 2).all fun f => (List.range 2).all fun g =>
      cost f g g == 0 && cost f g (1-g) == 4) = true := by decide

def plus (a b : List Nat) := List.zipWith (· + ·) a b
def ints (xs : List Bool) := xs.map Bool.toNat
def bit (row : List Nat) (i : Nat) := decide (row[i]! > 0)

def answer (w : List Bool) (i j a : Nat) : Bool :=
  let f := i/3%2
  let gold := j/2
  let code := (w[18+16*i+4*j+a]!).toNat
  cost f gold ((code+j%2)%2) == 0

def flags (d a n r : Bool) := [d,a,n,r,a && !d,d && !a,!d && !a,a && !n,a && !r,
  a && n && !r,a && r && !n,a && n && r,!d && a && n && r]

def row (w : List Bool) (i j : Nat) :=
  let get := answer w i j
  flags (get 0) (get 1) (get 2) (get 3)

def cell (w : List Bool) (z : Nat) :=
  let u := row w (z/2) (2*(z%2))
  let v := row w (z/2) (2*(z%2)+1)
  plus (ints u) (ints v) ++ ints ([0,1,2,3,11].map fun j => u[j]! && v[j]!)

def effort (v : List Bool) := (!v[0]!).toNat + (!v[0]! && !v[1]!).toNat

def contrast (w : List Bool) (z rev : Nat) : List Nat :=
  let j := 2*(z%2)+rev
  let lo := row w (3*(z/2)) j
  let hi := row w (3*(z/2)+2) j
  let a := effort lo
  let b := effort hi
  [decide (b>a),a==b,decide (b<a)].map Bool.toNat ++ [b-a,a-b] ++
    ints [lo[0]! && !hi[0]!,!lo[0]! && hi[0]!]

def econ (w : List Bool) (k : Nat) :=
  let good := fun i => w[2+4*k+i]! == (decide (2*k+1 < 4) != decide (i ≥ 2))
  let x := good 0
  let y := good 1
  let u := good 2
  let v := good 3
  plus (ints [x,y,x && y]) (ints [u,v,u && v]) ++ ints [x && u,y && v,x && y && u && v]

def role (s : String) :=
  let w := s.toList.map (· == '1')
  let cells := (List.range 24).map (cell w)
  let blocks := (List.range 12).map fun i =>
    ints ((List.range 5).map fun j => bit cells[2*i]! (13+j) && bit cells[2*i+1]! (13+j))
  let diffs := (List.range 8).map fun z => plus (contrast w z 0) (contrast w z 1)
  let prices := (List.range 4).map (econ w)
  let anyAt := fun j => bit diffs[1]! j || bit diffs[3]! j
  let bothAt := fun j => bit diffs[1]! j && bit diffs[3]! j
  let fs := [!w[0]! && w[1]!,anyAt 0,anyAt 2,bothAt 0,bothAt 2,
    blocks.any (fun b => bit b 0),blocks.any (fun b => bit b 4),
    prices.all (fun b => bit b 3),prices.all (fun b => bit b 4)]
  ints fs ++ cells.flatten ++ blocks.flatten ++ diffs.flatten ++ prices.flatten

def audit (s : String) :=
  (s.splitOn " ").foldl (fun acc word => plus acc (role word)) (List.replicate 581 0)

end Thickness
