import Intervention
namespace Intervention

/-- Each incidence records a reader that can see an extra pulse. -/
def hits (qs : List Probe) (w : Link) := qs.filterMap (fun q => spill q w)

theorem sparse_cover (xs : List Port) (u : xs.length ≤ 2) :
    ∃ f g, ∀ r ∈ xs, r = f ∨ r = g := by
  match xs with
  | [] => exact ⟨0,0,by simp⟩
  | [a] => exact ⟨a,a,by simp⟩
  | [a,b] => exact ⟨a,b,by simp⟩
  | _::_::_::_ => simp at u

def strike (p : Fin 16) (w : Link) : Nat :=
  let (i,j) := endpoints w
  if p.val.testBit i.val == p.val.testBit j.val then 0 else 1

theorem max_split : ∀ p : Fin 16, strike p 1 + strike p 2 + strike p 3 +
    strike p 4 + strike p 5 + strike p 6 ≤ 4 := by decide +kernel

theorem count_cons (q : Probe) (qs : List Probe) (w : Link) :
    (hits (q::qs) w).length = (hits qs w).length + strike q.pulse w := by
  simp only [hits,List.filterMap_cons,spill,strike]
  split <;> simp_all

theorem total_hits (qs : List Probe) :
    (hits qs 1).length + (hits qs 2).length + (hits qs 3).length +
    (hits qs 4).length + (hits qs 5).length + (hits qs 6).length ≤ 4*qs.length := by
  induction qs with
  | nil => simp [hits]
  | cons q qs ih =>
    simp only [count_cons,List.length_cons]
    have := max_split q.pulse
    omega

theorem insufficient (qs : List Probe) (n : Nat) (h : 4*qs.length < 6*(n+1)) :
    ∃ w : Link, w ≠ 0 ∧ (hits qs w).length ≤ n := by
  have b := total_hits qs
  by_cases h1 : (hits qs 1).length ≤ n
  · exact ⟨1,by decide,h1⟩
  by_cases h2 : (hits qs 2).length ≤ n
  · exact ⟨2,by decide,h2⟩
  by_cases h3 : (hits qs 3).length ≤ n
  · exact ⟨3,by decide,h3⟩
  by_cases h4 : (hits qs 4).length ≤ n
  · exact ⟨4,by decide,h4⟩
  by_cases h5 : (hits qs 5).length ≤ n
  · exact ⟨5,by decide,h5⟩
  exact ⟨6,by decide,by omega⟩

/-- At most four fixed rounds leave a link visible at at most two readers.
One can suppress residuals under the link, the other mimic them under none. -/
theorem fixed_lower (qs : List Probe) (ok : solves (fixed qs)) : 5 ≤ qs.length := by
  apply Classical.byContradiction
  intro small
  obtain ⟨w,diff,u⟩ := insufficient qs 2 (by omega)
  obtain ⟨f,g,c⟩ := sparse_cover _ u
  apply diff
  apply ok (w,f) (0,g)
  apply (fixed_iff _ _ _ _ _).mpr
  intro q hq
  exact collide q w f g (fun r hr => c r (List.mem_filterMap.mpr ⟨q,hq,hr⟩))

/-- Follow the zero transcript until just before the final intervention.
The no-link world's fault identity can be chosen to match that last round. -/
def path : Plan → List Nat → List Probe
  | [], _ => []
  | f::fs, h => f h :: path fs (0::h)

theorem path_length (p : Plan) (h : List Nat) : (path p h).length = p.length := by
  induction p generalizing h with
  | nil => rfl
  | cons _ _ ih => simp [path,ih]

theorem quiet_prefix (p : Plan) (last : List Nat → Probe) (w : Link) (f : Port)
    (h : List Nat) (cover : ∀ r ∈ hits (path p h) w, r = f) :
    ∃ g, together accepts (w,f) (0,g) (p ++ [last]) h := by
  induction p generalizing h with
  | nil =>
    let q := last h
    let g := (spill q w).getD 0
    have c : ∀ r, spill q w = some r → r = f ∨ r = g :=
      fun r hr => .inr (by simp [g,hr])
    obtain ⟨r,a,b⟩ := collide q w f g c
    exact ⟨g,r,a,b,trivial⟩
  | cons x xs ih =>
    rw [path] at cover
    obtain ⟨g,t⟩ := ih (0::h) (by
      intro r hr
      obtain ⟨q,hq,hqr⟩ := List.mem_filterMap.mp hr
      exact cover r (List.mem_filterMap.mpr ⟨q,List.mem_cons_of_mem _ hq,hqr⟩))
    have a : accepts (w,f) (x h) 0 := by
      cases hx : spill (x h) w with
      | none => exact .inl (by simp [clean,hx])
      | some r =>
        have eq := cover r (List.mem_filterMap.mpr ⟨x h,by simp,hx⟩)
        exact .inr (by simp [clean,hx,eq])
    exact ⟨g,0,a,Or.inl (zero _).symm,t⟩

theorem adaptive_lower (p : Plan) (ok : solves p) : 4 ≤ p.length := by
  apply Classical.byContradiction
  intro short
  have split : p = [] ∨ ∃ (l : Plan) (last : List Nat → Probe), p = l ++ [last] := by
    cases h : p.reverse with
    | nil => exact .inl (by simpa using congrArg List.reverse h)
    | cons x xs => exact .inr ⟨xs.reverse,x,by simpa using congrArg List.reverse h⟩
  rcases split with rfl|⟨l,last,rfl⟩
  · exact (by decide : (1 : Link) ≠ 0) (ok (1,0) (0,0) trivial)
  ·
    simp only [List.length_append,List.length_cons,List.length_nil] at short
    obtain ⟨w,diff,u⟩ := insufficient (path l []) 1 (by rw [path_length]; omega)
    have c : ∃ f, ∀ r ∈ hits (path l []) w, r = f := by
      cases he : hits (path l []) w with
      | nil => exact ⟨0,by simp⟩
      | cons a as =>
        rw [he] at u
        have z : as = [] := by simpa using u
        exact ⟨a,by simp [z]⟩
    obtain ⟨f,hf⟩ := c
    obtain ⟨g,t⟩ := quiet_prefix l last w f [] hf
    exact diff (ok _ _ t)

end Intervention
