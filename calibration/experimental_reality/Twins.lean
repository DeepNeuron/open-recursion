import Trial

namespace Reality

/-- A common report for any adaptive policy. Either echo the requested
response or suppress it, per time and sensor. No future query is used. -/
def replay (p : Policy) (m : Nat) (echo : Nat → Nat → Bool) (t : Nat) : Vector :=
  let u := p t (fun j _h i => if i < m then replay p m echo j i else 0)
  fun i => if echo t i then u i else 0
termination_by t

theorem replay_eq (p : Policy) (m : Nat) (echo : Nat → Nat → Bool) (t i : Nat) :
    replay p m echo t i = if echo t i then request p m (replay p m echo) t i else 0 := by
  rw [replay]
  rfl

/-- Even a private random choice of queries cannot help against a
mechanism allowed to observe each delivered query and echo it freely. -/
theorem unrestricted (p : Policy) (m n : Nat) :
    ∃ y, physical p m n 0 0 y ∧ ∀ t i, y t i = request p m y t i := by
  let y := replay p m (fun _ _ => true)
  have eq : ∀ t i, y t i = request p m y t i := fun t i => replay_eq p m _ t i
  refine ⟨y,⟨[],[],by simp,by simp,?_⟩,eq⟩
  intro t _ _
  exact ⟨1,by decide,fun i _ => by simpa [mix] using eq t i⟩

def interval (lo n : Nat) := (List.range n).map (fun i => lo+i)

theorem inside (lo n t : Nat) : t ∈ interval lo n ↔ lo ≤ t ∧ t < lo+n := by
  simp only [interval,List.mem_map,List.mem_range]
  constructor
  · rintro ⟨i,hi,eq⟩
    omega
  · intro h
    exact ⟨t-lo,by omega,by omega⟩

theorem unique_interval (lo n : Nat) : (interval lo n).Nodup :=
  List.Pairwise.map _ (fun _ _ h e => h (Nat.add_left_cancel e)) List.nodup_range

def atTime (x : Trace) (k : Nat) : Mode :=
  ⟨x k,fun t => if t = k then 1 else 0⟩

def atSensor (x : Trace) (k : Nat) : Mode :=
  ⟨fun i => if i = k then 1 else 0,fun t => x t k⟩

theorem time_mix (x : Trace) (ks : List Nat) (nd : ks.Nodup) (i t : Nat) :
    mix (ks.map (atTime x)) i t = if t ∈ ks then x t i else 0 := by
  induction ks with
  | nil => simp [mix]
  | cons k ks ih =>
    obtain ⟨out,uniq⟩ := List.nodup_cons.mp nd
    by_cases eq : t = k
    · subst t
      simp [mix,atTime,ih uniq,out]
    · simp [mix,atTime,ih uniq,eq]

theorem sensor_mix (x : Trace) (ks : List Nat) (nd : ks.Nodup) (i t : Nat) :
    mix (ks.map (atSensor x)) i t = if i ∈ ks then x t i else 0 := by
  induction ks with
  | nil => simp [mix]
  | cons k ks ih =>
    obtain ⟨out,uniq⟩ := List.nodup_cons.mp nd
    by_cases eq : i = k
    · subst i
      simp [mix,atSensor,ih uniq,out]
    · simp [mix,atSensor,ih uniq,eq]

/-- Zero reports first, then faithful echoes. In one explanation the
initial signals were cancelled. In the other only the echoes were forged. -/
theorem short (p : Policy) (m n r s d q : Nat) (few : n ≤ r+s+d+q) :
    ¬ separates p m n r s d q := by
  let echo := fun t (_ : Nat) => decide (d+r ≤ t)
  let y := replay p m echo
  let u := request p m y
  have eq (t i) : y t i = if d+r ≤ t then u t i else 0 := by
    simpa [echo] using replay_eq p m echo t i
  intro h
  apply h y
  · refine ⟨(interval d r).map (atTime (fun t i => -u t i)),List.range d,
      by simp [interval],by simp,?_⟩
    intro t _ clean
    simp only [List.mem_range] at clean
    refine ⟨1,by decide,?_⟩
    intro i _
    rw [eq,time_mix _ _ (unique_interval _ _)]
    simp only [inside]
    change _ = u t i * 1 + _
    simp only [Int.mul_one]
    split <;> split <;> omega
  · refine ⟨(interval (d+r) s).map (atTime u),interval (d+r+s) q,
      by simp [interval],by simp [interval],?_⟩
    intro t lt clean i _
    rw [inside] at clean
    rw [eq,time_mix _ _ (unique_interval _ _)]
    simp only [inside]
    split <;> split <;> omega

/-- Suppress the first r channels and echo the rest, for any duration. -/
theorem narrow (p : Policy) (m n r s d q : Nat) (few : m ≤ r+s) :
    ¬ separates p m n r s d q := by
  let echo := fun (_ : Nat) i => decide (r ≤ i)
  let y := replay p m echo
  let u := request p m y
  have eq (t i) : y t i = if r ≤ i then u t i else 0 := by
    simpa [echo] using replay_eq p m echo t i
  intro h
  apply h y
  · refine ⟨(interval 0 r).map (atSensor (fun t i => -u t i)),[],
      by simp [interval],by simp,?_⟩
    intro t _ _
    refine ⟨1,by decide,?_⟩
    intro i _
    rw [eq,sensor_mix _ _ (unique_interval _ _)]
    simp only [inside]
    change _ = u t i * 1 + _
    simp only [Int.mul_one]
    split <;> split <;> omega
  · refine ⟨(interval r s).map (atSensor u),[],by simp [interval],by simp,?_⟩
    intro t _ _ i lt
    rw [eq,sensor_mix _ _ (unique_interval _ _)]
    simp only [inside]
    split <;> split <;> omega

theorem frontier (m n r s d q : Nat) :
    (∃ p, separates p m n r s d q) ↔ r+s < m ∧ r+s+d+q < n := by
  constructor
  · rintro ⟨p,ok⟩
    exact ⟨Nat.lt_of_not_ge (fun le => narrow p m n r s d q le ok),
      Nat.lt_of_not_ge (fun le => short p m n r s d q le ok)⟩
  · exact fun h => ⟨sweep,sweep_ok m n r s d q h.1 h.2⟩

end Reality
#print axioms Reality.unrestricted
#print axioms Reality.frontier
