import Sweep

namespace Reality

abbrev Trace := Nat → Vector
abbrev Policy := (t : Nat) → ((j : Nat) → j < t → Vector) → Vector

/-- The policy sees only previous reports from the m measured channels. -/
def request (p : Policy) (m : Nat) (y : Trace) (t : Nat) : Vector :=
  p t (fun j _ i => if i < m then y j i else 0)

def physical (p : Policy) (m n r d : Nat) (y : Trace) :=
  ∃ (gs : List Mode) (bad : List Nat), gs.length ≤ r ∧ bad.length ≤ d ∧
  ∀ t < n, t ∉ bad → ∃ x : Int, x ≠ 0 ∧
    ∀ i < m, y t i = request p m y t i * x + mix gs i t

def artifact (m n s q : Nat) (y : Trace) :=
  ∃ (gs : List Mode) (bad : List Nat), gs.length ≤ s ∧ bad.length ≤ q ∧
  ∀ t < n, t ∉ bad → ∀ i < m, y t i = mix gs i t

def separates (p : Policy) (m n r s d q : Nat) :=
  ∀ y, physical p m n r d y → artifact m n s q y → False

def sweep : Policy := fun t _ => pattern t

theorem retain (ts bad : List Nat) (uniq : ts.Nodup) :
    ∃ keep : List Nat, keep.Nodup ∧ ts.length ≤ keep.length + bad.length ∧
      ∀ t ∈ keep, t ∈ ts ∧ t ∉ bad := by
  induction bad generalizing ts with
  | nil => exact ⟨ts,uniq,by simp,by simp⟩
  | cons b bs ih =>
    obtain ⟨keep,h,l,ok⟩ := ih (ts.erase b) (uniq.erase b)
    refine ⟨keep,h,?_,?_⟩
    · simp only [List.length_cons]
      by_cases e : b ∈ ts
      · rw [List.length_erase_of_mem e] at l
        omega
      · rw [List.erase_of_not_mem e] at l
        omega
    · intro t mem
      obtain ⟨m,no⟩ := ok t mem
      have ne : t ≠ b := by
        rintro rfl
        exact (List.Nodup.not_mem_erase uniq) m
      exact ⟨List.mem_of_mem_erase m,by simp [no,ne]⟩

/-- Sufficiency. Each hypothesis gets its own modes and its own arbitrary
trials. Discard the union, then subtract the two nuisance mixtures. -/
theorem sweep_ok (m n r s d q : Nat) (width : r+s < m) (rounds : r+s+d+q < n) :
    separates sweep m n r s d q := by
  classical
  rintro y ⟨gs,a,hg,ha,live⟩ ⟨hs,b,hh,hb,fake⟩
  obtain ⟨keep,uniq,len,ok⟩ := retain (List.range n) (a++b) List.nodup_range
  simp only [List.length_range,List.length_append] at len
  let ts := keep.take (r+s+1)
  have size : ts.length = r+s+1 := by simp [ts]; omega
  have both (t) (ht : t ∈ ts) : t < n ∧ t ∉ a ∧ t ∉ b := by
    have := ok t (List.mem_of_mem_take ht)
    simpa using this
  have data (t) (ht : t ∈ ts) := live t (both t ht).1 (both t ht).2.1
  let x := fun t => if h : t ∈ ts then Classical.choose (data t h) else 0
  have eq (t) (ht : t ∈ ts) :
      x t ≠ 0 ∧ ∀ i < m, y t i = pattern t i * x t + mix gs i t := by
    simp only [x,dif_pos ht]
    exact Classical.choose_spec (data t ht)
  have bound := independent ts uniq.take (hs ++ gs.map negate) x
    (fun t h => (eq t h).1) (by
      intro t h i le
      obtain ⟨lt,_,out⟩ := both t h
      have p := (eq t h).2 i (by omega)
      have z := fake t lt out i (by omega)
      rw [mix_append,mix_neg]
      omega)
  simp only [List.length_append,List.length_map] at bound
  omega

end Reality
#print axioms Reality.sweep_ok
