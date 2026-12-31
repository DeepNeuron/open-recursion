import Horizon

namespace Cave
variable {S A Y : Type} (L : Lab S A Y)

/-- A finite lower certificate. All prefixes and all separating follow-ups
have length at most h, so the longest reset experiment costs at most 2h. -/
def panel (h n : Nat) :=
  ∃ ws : List (List A), ws.length = n ∧ (∀ w ∈ ws, w.length ≤ h) ∧
    ws.Pairwise (fun u v => ∃ z : List A, z.length ≤ h ∧
      visible L (u ++ z) ≠ visible L (v ++ z))

theorem more {h n k} (le : h ≤ k) (p : panel L h n) : panel L k n := by
  obtain ⟨ws,len,bound,pairs⟩ := p
  refine ⟨ws,len,fun w m => Nat.le_trans (bound w m) le,?_⟩
  apply pairs.imp
  rintro _ _ ⟨z,hz,ne⟩
  exact ⟨z,Nat.le_trans hz le,ne⟩

theorem count {X : Type} [DecidableEq X] (xs ys : List X)
    (different : xs.Nodup) (included : ∀ x ∈ xs, x ∈ ys) : xs.length ≤ ys.length := by
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨absent,uniq⟩ := List.nodup_cons.mp different
    have m := included x (by simp)
    have h := ih (ys.erase x) uniq (by
      intro y mem
      have ne : y ≠ x := by rintro rfl; contradiction
      exact (List.mem_erase_of_ne ne).mpr (included y (by simp [mem])))
    rw [List.length_erase_of_mem m] at h
    have pos : ys.length > 0 := by cases ys <;> simp_all
    simp; omega

theorem lower_states (states : List S) (cover : ∀ w, after L w ∈ states)
    {h n} (p : panel L h n) : n ≤ states.length := by
  classical
  obtain ⟨ws,rfl,_,pairs⟩ := p
  have nd : (ws.map (after L)).Nodup := by
    apply pairs.map
    rintro u v ⟨z,_,ne⟩ eq
    apply ne
    simp only [visible,after,run,List.foldl_append]
    simp only [after,run] at eq
    rw [eq]
  have h := count _ states nd (by
    intro x m
    obtain ⟨w,_,rfl⟩ := List.mem_map.mp m
    exact cover w)
  simpa using h

theorem largest (P : Nat → Prop) (zero : P 0) (b : Nat) :
    ∃ n, P n ∧ ∀ j ≤ b, P j → j ≤ n := by
  induction b with
  | zero => exact ⟨0,zero,fun _ h _ => h⟩
  | succ b ih =>
    by_cases top : P (b+1)
    · exact ⟨b+1,top,fun _ h _ => h⟩
    obtain ⟨n,h,k⟩ := ih
    refine ⟨n,h,?_⟩
    intro j le p
    have : j ≠ b+1 := by rintro rfl; contradiction
    exact k j (by omega) p

/-- Unknown finite apparatus. The sequence of maximum witnessed state
counts stabilizes at its global value. The enumeration never uses states
or its size and this theorem provides no observable stopping signal. -/
theorem in_limit (states : List S) (cover : ∀ w, after L w ∈ states) :
    ∃ n h, (∀ k ≥ h, panel L k n) ∧ ∀ k j, panel L k j → j ≤ n := by
  have zero : panel L 0 0 := ⟨[],rfl,by simp,by simp⟩
  obtain ⟨n,⟨h,p⟩,maximum⟩ := largest (fun n => ∃ h, panel L h n) ⟨0,zero⟩ states.length
  exact ⟨n,h,fun _ le => more L le p,fun k j q =>
    maximum j (lower_states L states cover q) ⟨k,q⟩⟩

def dark : Lab Unit Unit Nat := ⟨(),fun _ _ => (),fun _ => 0⟩

/-- A dark chamber changes its reading once. The histories before the
change are distinguishable by how long one has to wait. -/
theorem clock_panel (b : Nat) : panel (delayed dark b 1) (b+1) (b+2) := by
  refine ⟨(List.range (b+2)).map (fun i => List.replicate i ()),by simp,?_,?_⟩
  · intro w mem
    obtain ⟨i,hi,rfl⟩ := List.mem_map.mp mem
    rw [List.mem_range] at hi
    simp; omega
  · rw [List.pairwise_map]
    apply List.pairwise_lt_range.imp_of_mem
    intro i j _ mj lt
    rw [List.mem_range] at mj
    refine ⟨List.replicate (b+1-j) (),by simp,?_⟩
    simp only [delayed_read,List.length_append,List.length_replicate]
    rw [if_pos (by omega),if_neg (by omega)]
    exact Nat.zero_ne_one

/-- Even knowing that the implementation is finite gives no uniformly
sound finite procedure for bounding its observable state count. -/
theorem no_count_bound (p : Inquiry Unit) :
    ∃ b, verdict (delayed dark b 1) p = verdict dark p ∧
      verdict dark p < b+2 ∧ panel (delayed dark b 1) (b+1) (b+2) := by
  obtain ⟨n,same⟩ := horizon dark p
  let b := n + verdict dark p
  refine ⟨b,same _ ?_,by unfold b; omega,clock_panel b⟩
  intro w h
  rw [delayed_read,if_pos (by unfold b; omega)]

end Cave
#print axioms Cave.in_limit
#print axioms Cave.no_count_bound
