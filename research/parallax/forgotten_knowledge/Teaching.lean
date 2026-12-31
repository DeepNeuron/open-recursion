import Value

namespace Forgotten

/-- Number of cases on which a fixed decoder says yes. Unlisted entries
    default to no, as in expense. -/
def mass : List Nat → List Bool → Nat
  | [], _ => 0
  | _ :: _, [] => 0
  | n :: ns, b :: bs => (if b then n else 0) + mass ns bs

@[simp]
theorem mass_nil (ns : List Nat) : mass ns [] = 0 := by cases ns <;> rfl

def opposite : List Nat → List Bool → List Bool
  | [], _ => []
  | _ :: ns, [] => true :: opposite ns []
  | _ :: ns, b :: bs => (!b) :: opposite ns bs

theorem complementary (cs : List Cell) (d : List Bool) :
    expense cs d + expense (cs.map swap) d = (cs.map size).sum ∧
    expense cs d + expense cs (opposite (cs.map size) d) = (cs.map size).sum := by
  induction cs generalizing d with
  | nil => simp [expense]
  | cons c cs ih =>
    cases d with
    | nil =>
      have h := ih []
      simp only [expense, opposite, List.map_cons, List.sum_cons, size, swap, if_true]
      omega
    | cons b bs =>
      have h := ih bs
      cases b <;> simp only [expense, opposite, List.map_cons, List.sum_cons, size, swap,
        Bool.not_true, Bool.not_false, Bool.false_eq_true, if_false, if_true] <;> omega

theorem parity (cs : List Cell) (d : List Bool) :
    (expense cs d + positive cs) % 2 = mass (cs.map size) d % 2 := by
  induction cs generalizing d with
  | nil => rfl
  | cons c cs ih =>
    cases d with
    | nil =>
      have h := ih []
      simp only [mass,mass_nil,expense,positive,List.map_cons] at *
      omega
    | cons b bs =>
      have h := ih bs
      cases b <;> simp [expense,mass,positive,size] <;> omega

theorem isolate (ns : List Nat) (odd : 0 < oddCount ns) :
    ∃ d, mass ns d % 2 = 1 := by
  induction ns with
  | nil => simp [oddCount] at odd
  | cons n ns ih =>
    rw [oddCount] at odd
    by_cases h : n % 2 = 1
    · exact ⟨[true], by simp [mass,mass_nil,h]⟩
    obtain ⟨d,hd⟩ := ih (by omega)
    exact ⟨false :: d, by simp [mass,hd]⟩

def Task (ns : List Nat) (p : Nat) (cs : List Cell) :=
  cs.map size = ns ∧ positive cs = p

/-- A fixed decoder cannot strictly beat the constant on all balanced tasks. -/
theorem no_teacher (ns : List Nat) (p : Nat) (even : ns.sum = 2*p) (d : List Bool) :
    ∃ cs, Task ns p cs ∧ p ≤ expense cs d := by
  obtain ⟨cs,shape,pos,_⟩ := sharp ns p (by omega)
  obtain ⟨eq,total,_⟩ := symmetry cs
  have h := (complementary cs d).1
  rw [shape] at total h
  by_cases le : p ≤ expense cs d
  · exact ⟨cs,⟨shape,pos⟩,le⟩
  exact ⟨cs.map swap,⟨eq.trans shape,by omega⟩,by omega⟩

/-- Commit both policies before seeing the task. One later bit chooses one.
    The two precommitted policies are allowed to be arbitrary. -/
theorem one_bit_iff (ns : List Nat) (p : Nat) (even : ns.sum = 2*p) :
    (∃ d e, ∀ cs, Task ns p cs → min (expense cs d) (expense cs e) < p) ↔
      0 < oddCount ns := by
  constructor
  · rintro ⟨d,e,win⟩
    obtain ⟨cs,shape,pos,err⟩ := sharp ns p (by omega)
    have better := win cs ⟨shape,pos⟩
    have hd := optimal cs d
    have he := optimal cs e
    have bound := balanced ns p even
    unfold gain at bound
    omega
  · intro odd
    obtain ⟨d,hd⟩ := isolate ns odd
    refine ⟨d, opposite ns d, ?_⟩
    rintro cs ⟨shape,pos⟩
    have h := parity cs d
    have s := (complementary cs d).2
    rw [shape,pos] at h
    rw [shape] at s
    omega

end Forgotten

namespace Forgotten

theorem below_total (ns : List Nat) (d : List Bool) : mass ns d ≤ ns.sum := by
  induction ns generalizing d with
  | nil => exact Nat.le_refl _
  | cons n ns ih =>
    cases d with
    | nil => simp
    | cons b bs =>
      have h := ih bs
      cases b <;> simp [mass] <;> omega

theorem constant_cost (cs : List Cell) : expense cs [] = positive cs := by
  induction cs <;> simp_all [expense,positive]

/-- Place u positives inside a policy's yes region and v outside.
    Neither placement needs to respect cell boundaries. -/
theorem place (ns : List Nat) (d : List Bool) (u v : Nat)
    (inside : u ≤ mass ns d) (outside : v + mass ns d ≤ ns.sum) :
    ∃ cs, Task ns (u+v) cs ∧ expense cs d + u = mass ns d + v := by
  induction ns generalizing d u v with
  | nil =>
    simp [mass] at inside outside
    exact ⟨[], ⟨rfl, by simp [inside,outside,positive]⟩, by simp [inside,outside,expense,mass]⟩
  | cons n ns ih =>
    cases d with
    | nil =>
      simp at inside outside
      obtain ⟨cs,shape,pos,_⟩ := sharp (n::ns) v (by simp; omega)
      exact ⟨cs,⟨shape,by simp [inside,pos]⟩,by simp [constant_cost,inside,pos]⟩
    | cons b bs =>
      cases b
      · simp [mass] at inside outside ⊢
        let a := min n v
        have bound := below_total ns bs
        obtain ⟨cs,⟨shape,pos⟩,err⟩ := ih bs u (v-a) inside (by omega)
        refine ⟨⟨a,n-a⟩::cs, ⟨?_,?_⟩,?_⟩ <;>
          simp [size,shape,positive,pos,expense] <;> omega
      · simp [mass] at inside outside ⊢
        let a := min n u
        obtain ⟨cs,⟨shape,pos⟩,err⟩ := ih bs (u-a) v (by omega) (by omega)
        refine ⟨⟨a,n-a⟩::cs, ⟨?_,?_⟩,?_⟩ <;>
          simp [size,shape,positive,pos,expense] <;> omega

/-- Supplementary upper bound. Some balanced task defeats a promise
    to save two mistakes, even for noncomplementary policies. -/
theorem one_bit_ceiling (ns : List Nat) (p : Nat) (even : ns.sum = 2*p)
    (d e : List Bool) :
    ∃ cs, Task ns p cs ∧ p ≤ min (expense cs d) (expense cs e) + 1 := by
  have cap := below_total ns d
  let u := mass ns d / 2
  obtain ⟨cs,⟨shape,pos⟩,err⟩ := place ns d u (p-u) (by omega) (by omega)
  obtain ⟨eq,total,_⟩ := symmetry cs
  have hd := (complementary cs d).1
  have he := (complementary cs e).1
  rw [shape] at total hd he
  by_cases high : p ≤ expense cs e
  · exact ⟨cs,⟨shape,by omega⟩,by omega⟩
  exact ⟨cs.map swap,⟨eq.trans shape,by omega⟩,by omega⟩

end Forgotten
