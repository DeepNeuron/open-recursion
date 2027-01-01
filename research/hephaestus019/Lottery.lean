import Facts

namespace MoralAttention
open World

abbrev Bill := World → Nat
def total (f : Bill) := f a + f b + f c + f d

/-- A necessary accounting identity for each tree. The lower bound
works even if arbitrary redistribution across worlds is allowed. -/
def Account (H D : Nat) (f : Bill) :=
  ∃ k s, Reach 3 4 k s ∧ total f = (4-k)*H + s*D

theorem ticket_floor {H D : Nat} {f : Bill} (h : Account H D f) :
    2 * min H (2*D) ≤ total f := by
  obtain ⟨k,s,p,e⟩ := h
  have h1 := exchange p
  have h2 := limits p
  let M := min H (2*D)
  have l := Nat.mul_le_mul_right M (show 4 ≤ 2*(4-k)+s by omega)
  have u := Nat.mul_le_mul_left (2*(4-k)) (show M ≤ H by omega)
  have v := Nat.mul_le_mul_left s (show M ≤ 2*D by omega)
  rw [Nat.add_mul] at l
  rw [Nat.mul_assoc 2 (4-k) H] at u
  rw [Nat.mul_left_comm] at v
  omega

def bill (fs : List Bill) (i : World) := (fs.map fun f => f i).sum
def Under (fs : List Bill) (t : Nat) := ∀ i, bill fs i ≤ t

theorem accounting (fs : List Bill) : total (bill fs) = (fs.map total).sum := by
  induction fs with
  | nil => rfl
  | cons f fs ih =>
    simp only [total, bill, List.map_cons, List.sum_cons] at *
    omega

theorem hidden_floor (H D : Nat) (fs : List Bill)
    (ok : ∀ f ∈ fs, Account H D f) (t : Nat) (h : Under fs t) :
    fs.length * min H (2*D) ≤ 2*t := by
  have low : fs.length * (2*min H (2*D)) ≤ (fs.map total).sum := by
    clear h
    induction fs with
    | nil => simp
    | cons f fs ih =>
      have m := ticket_floor (ok f (by simp))
      have n := ih (fun g e => ok g (by simp [e]))
      rw [List.length_cons, Nat.succ_mul, List.map_cons, List.sum_cons]
      omega
  rw [← accounting, Nat.mul_left_comm] at low
  unfold total at low
  have := h a; have := h b; have := h c; have := h d
  omega

/-- Above the threshold even one ticket missing an urgent subject
forces strict excess over the optimum. -/
theorem strict_ticket {H D k s : Nat} (high : 2*D < H) (p : Reach 3 4 k s)
    (miss : k < 4) : 4*D < (4-k)*H + s*D := by
  have x := exchange p
  have a := Nat.mul_le_mul_right D (show 4 ≤ 2*(4-k)+s by omega)
  have b := Nat.mul_lt_mul_of_pos_left high (show 0 < 4-k by omega)
  rw [Nat.add_mul, Nat.mul_assoc] at a
  rw [Nat.mul_left_comm] at b
  omega

def directBill (H : Nat) (side : Bool) : Bill :=
  fun i => if AB i = side then 0 else H

/-- Always protect the dependent. A fair coin chooses which pair to
protect immediately. No information is acquired on either ticket. -/
theorem coin (H D : Nat) :
    (∀ side, Account H D (directBill H side)) ∧
    Under [directBill H true, directBill H false] H := by
  constructor
  · intro side
    refine ⟨2,0,.keep (by decide) (by decide),?_⟩
    cases side <;> simp [total, directBill, AB] <;> omega
  · intro i
    cases i <;> simp [bill, directBill, AB]

/-- The two-pair inquiry followed by protecting both members. -/
theorem certain (H D : Nat) :
    Account H D (fun _ => D) ∧ Under [fun _ => D] D := by
  refine ⟨⟨4,4,witness,?_⟩,?_⟩
  · simp [total]; omega
  · intro i; simp [bill]

/-- With visible draws each ticket has to face its own worst loss.
Either it misses an urgent subject or it sacrifices the dependent. -/
theorem visible_floor {H D k s t : Nat} (p : Reach 3 4 k s)
    (u : k < 4 → H ≤ t) (v : 0 < s → D ≤ t) : min H D ≤ t := by
  have := exchange p
  omega

#print axioms ticket_floor
#print axioms accounting
#print axioms hidden_floor
#print axioms strict_ticket
#print axioms coin
#print axioms certain
#print axioms visible_floor
end MoralAttention
