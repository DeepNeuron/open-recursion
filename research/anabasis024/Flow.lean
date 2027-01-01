import Init

/- ANABASIS-024. The cut criterion for legal histories.
   A list of lanes represents individual available uses. No path or clock
   is supplied to the criterion. All sums and inventories are integral. -/
namespace Actuality
variable {V U : Type}

structure Sites (V : Type) where
  nodes : List V
  unique : nodes.Nodup
  covers : ∀ v, v ∈ nodes

abbrev Cut (V : Type) := V → Bool
abbrev Lane (V : Type) := V × V

def tally (w : U → Int) : List U → Int
  | [] => 0
  | x :: xs => w x + tally w xs

theorem appendSum (w : U → Int) (a b : List U) :
    tally w (a ++ b) = tally w a + tally w b := by
  induction a with
  | nil => simp [tally]
  | cons _ _ ih => simp only [List.cons_append, tally, ih]; omega

theorem nonneg (xs : List U) (w : U → Int) (h : ∀ x, 0 ≤ w x) :
    0 ≤ tally w xs := by
  induction xs with
  | nil => exact Int.le_refl _
  | cons x _ ih => have := h x; rw [tally]; omega

theorem compareSum (xs : List U) (f g : U → Int)
    (h : ∀ x ∈ xs, f x ≤ g x) : tally f xs ≤ tally g xs := by
  induction xs with
  | nil => exact Int.le_refl _
  | cons x xs ih =>
    have := h x (by simp)
    have := ih fun y hy => h y (by simp [hy])
    rw [tally, tally]; omega

theorem fourSum (xs : List U) (a b c d : U → Int)
    (h : ∀ x, a x + b x ≤ c x + d x) :
    tally a xs + tally b xs ≤ tally c xs + tally d xs := by
  induction xs with
  | nil => simp [tally]
  | cons x _ ih => have := h x; simp only [tally]; omega

def mass (cap f : V → Int) (s : Cut V) (x : V) : Int :=
  if s x then cap x - f x else 0

def hit (s : Cut V) (e : Lane V) : Int :=
  if s e.2 && !s e.1 then 1 else 0

def slack (vs : Sites V) (cap f : V → Int) (es : List (Lane V)) (s : Cut V) :=
  tally (mass cap f s) vs.nodes + tally (hit s) es

def Pass (vs : Sites V) (cap f : V → Int) (es : List (Lane V)) :=
  ∀ s, 0 ≤ slack vs cap f es s

variable (vs : Sites V) (cap f : V → Int) (es : List (Lane V))

theorem emptyTight : slack vs cap f es (fun _ => false) = 0 := by
  have zero {U : Type} (xs : List U) : tally (fun _ => 0) xs = 0 := by
    induction xs <;> simp_all [tally]
  unfold slack
  change tally (fun _ => 0) vs.nodes + tally (fun _ => 0) es = 0
  simp [zero]

theorem unionTight (ok : Pass vs cap f es) (s t : Cut V)
    (hs : slack vs cap f es s = 0) (ht : slack vs cap f es t = 0) :
    slack vs cap f es (fun x => s x || t x) = 0 := by
  let j := fun x => s x || t x
  let m := fun x => s x && t x
  have a := fourSum vs.nodes (mass cap f j) (mass cap f m)
    (mass cap f s) (mass cap f t) (by
      intro x; cases h : s x <;> cases k : t x <;> simp [mass, j, m, h, k])
  have b := fourSum es (hit j) (hit m) (hit s) (hit t) (by
    rintro ⟨u,v⟩
    cases h : s u <;> cases k : s v <;> cases l : t u <;> cases n : t v <;>
      simp [hit, j, m, h, k, l, n])
  have c := ok j
  have d := ok m
  change slack vs cap f es j = 0
  unfold slack at hs ht c d ⊢
  omega

theorem collect (P : Cut V → Prop) (emp : P (fun _ => false))
    (join : ∀ s t, P s → P t → P (fun x => s x || t x)) (xs : List V) :
    ∃ s, P s ∧ ∀ x ∈ xs, ∀ t, P t → t x = true → s x = true := by
  induction xs with
  | nil => exact ⟨_, emp, by simp⟩
  | cons y ys ih =>
    obtain ⟨s, hs, all⟩ := ih
    by_cases ex : ∃ t, P t ∧ t y = true
    · obtain ⟨u, hu, hy⟩ := ex
      refine ⟨_, join s u hs hu, ?_⟩
      intro x hx t ht h
      rcases List.mem_cons.mp hx with rfl | hmem
      · simp [hy]
      · simp [all x hmem t ht h]
    · refine ⟨_, hs, ?_⟩
      intro x hx t ht h
      rcases List.mem_cons.mp hx with rfl | hmem
      · exact False.elim (ex ⟨t, ht, h⟩)
      · exact all x hmem t ht h

variable [DecidableEq V]

def point (v : V) (k : Int) (x : V) : Int := if x = v then k else 0

theorem pointSum (v : V) (k : Int) : tally (point v k) vs.nodes = k := by
  have h (xs : List V) (nd : xs.Nodup) :
      tally (point v k) xs = if v ∈ xs then k else 0 := by
    induction xs with
    | nil => simp [tally]
    | cons x xs ih =>
      obtain ⟨hn, hd⟩ := List.nodup_cons.mp nd
      by_cases he : x = v
      · subst x; simp [tally, point, ih hd, hn]
      · simp [tally, point, ih hd, he, Ne.symm he]
  simpa [vs.covers v] using h vs.nodes vs.unique

theorem shift (a b : V → Int) (u v : V) (k l : Int)
    (h : ∀ x, a x = b x + point u k x - point v l x) :
    tally a vs.nodes = tally b vs.nodes + k - l := by
  have aux (xs : List V) : tally a xs = tally b xs +
      tally (point u k) xs - tally (point v l) xs := by
    induction xs with
    | nil => simp [tally]
    | cons x _ ih => have := h x; simp only [tally]; omega
  simpa only [pointSum] using aux vs.nodes

/-- Choose a possible last arrival at an overloaded site. Its source must
    avoid every tight set excluding the destination. -/
theorem lastArrival (ok : Pass vs cap f es) (d : V) (over : cap d < f d) :
    ∃ u, (u,d) ∈ es ∧ ∀ t, slack vs cap f es t = 0 → t d = false → t u = false := by
  let P := fun t : Cut V => slack vs cap f es t = 0 ∧ t d = false
  have join : ∀ s t, P s → P t → P (fun x => s x || t x) := by
    intro s t hs ht
    exact ⟨unionTight vs cap f es ok s t hs.1 ht.1, by simp [hs.2, ht.2]⟩
  obtain ⟨s, ⟨tight, hd⟩, largest⟩ :=
    collect P ⟨emptyTight vs cap f es, rfl⟩ join vs.nodes
  have incoming : ∃ u, (u,d) ∈ es ∧ s u = false := by
    apply Classical.byContradiction
    intro none
    let t : Cut V := fun x => if x = d then true else s x
    have nodes := shift vs (mass cap f t) (mass cap f s) d d (cap d - f d) 0 (by
      intro x
      by_cases h : x = d
      · subst x; simp [t, mass, point, hd]
      · simp [t, mass, point, h])
    have edges := compareSum es (hit t) (hit s) (by
      rintro ⟨u,v⟩ h
      by_cases hv : v = d
      · subst v
        have hu : s u = true := by
          cases eq : s u
          · exact False.elim (none ⟨u, h, eq⟩)
          · rfl
        simp [hit, t, hu, hd]
      · by_cases hu : u = d
        · subst u; cases eq : s v <;> simp [hit, t, hv, hd, eq]
        · simp [hit, t, hv, hu])
    have := ok t
    unfold slack at tight this
    omega
  obtain ⟨u, hu, out⟩ := incoming
  refine ⟨u, hu, ?_⟩
  intro t h ht
  cases eq : t u with
  | false => rfl
  | true =>
    have := largest u (vs.covers u) t ⟨h, ht⟩ eq
    simp [out] at this

def undo (state : V → Int) (e : Lane V) (x : V) : Int :=
  state x + point e.1 1 x - point e.2 1 x

omit [DecidableEq V] in
theorem dropLane (a b : List (Lane V)) (e : Lane V) (s : Cut V) :
    slack vs cap f (a ++ e :: b) s = slack vs cap f (a ++ b) s + hit s e := by
  simp only [slack, appendSum, tally]
  omega

/-- Undoing the last transfer and consuming its lane together cost
    exactly one unit of slack on cuts the transfer leaves. -/
theorem undoSlack (a b : List (Lane V)) (e : Lane V) (s : Cut V) :
    slack vs cap (undo f e) (a ++ b) s =
      slack vs cap f (a ++ e :: b) s - hit s (e.2,e.1) := by
  have nodes := shift vs (mass cap (undo f e) s) (mass cap f s) e.2 e.1
    (if s e.2 then 1 else 0) (if s e.1 then 1 else 0) (by
      intro x
      by_cases h : x = e.1 <;> by_cases k : x = e.2
      · cases t : s x <;> simp [mass, undo, point, ← h, ← k, t] <;> omega
      · cases t : s x <;> simp [mass, undo, point, ← h, k, t] <;> omega
      · cases t : s x <;> simp [mass, undo, point, h, ← k, t] <;> omega
      · simp [mass, undo, point, h, k])
  rw [dropLane]
  simp only [slack, hit]
  cases h : s e.1 <;> cases k : s e.2 <;> simp [h,k] at nodes ⊢ <;> omega

end Actuality
