import Std
/- Backwards parity propagation on a seven-wire circuit.
   Sites in Lean are numbered from 0. A family can contain one decoder
   per allowed loss. A gate toggles the control in a decoder mask iff
   the decoder uses the target. -/
namespace Invention
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

def sites := List.range 7
def masks := List.range 128
def wt (x : Nat) := sites.countP x.testBit
def raw := [7,25,97,42,82,76,52,127]
def fits (x m : Nat) := sites.all fun i => !x.testBit i || m.testBit i
def choices (m : Nat) := raw.filter (fun x => fits x m)
def add (m c : Nat) := m ||| 2^c

structure Gate where
  c : Nat
  t : Nat
  hc : c ∈ sites
  ht : t ∈ sites
  ne : c ≠ t

def back (g : Gate) (x : Nat) :=
  if x.testBit g.t then x ^^^ 2^g.c else x

theorem undo (g : Gate) (x : Nat) : back g (back g x) = x := by
  unfold back
  cases h : x.testBit g.t <;> simp [Nat.testBit_xor, Nat.testBit_two_pow,
    g.ne, h, Nat.xor_assoc]

theorem growth : ∀ m ∈ masks, ∀ c ∈ sites,
    add m c ∈ masks ∧ wt (add m c) ≤ wt m + 1 := by decide +kernel

-- If at most four wires are covered, all possible raw decoders coincide.
-- If at most five are covered, some site is in every possible decoder.
def shape (m : Nat) : Bool :=
  let xs := choices m
  (xs.isEmpty || wt m ≥ 3) &&
  (wt m ≥ 5 || xs.all fun x => xs.all fun y => x == y) &&
  (wt m ≥ 6 || sites.any fun i => xs.all fun x => x.testBit i)

theorem geometry : ∀ m ∈ masks, shape m = true := by decide +kernel

variable {J : Type}
def covers (r : J → Nat) (m : Nat) :=
  ∀ j, ∀ i ∈ sites, (r j).testBit i = true → m.testBit i = true
def diverse (r : J → Nat) := ∀ i ∈ sites, ∃ j, (r j).testBit i = false
def distinct (r : J → Nat) := ∃ i j, r i ≠ r j

theorem propagate (r : J → Nat) (m : Nat) (h : covers r m) (g : Gate) :
    covers (back g ∘ r) (add m g.c) := by
  intro j i hi hj
  simp only [add, Nat.testBit_or, Nat.testBit_two_pow]
  by_cases he : g.c = i
  · simp [he]
  · have hx : (r j).testBit i = true := by
      simp only [Function.comp_apply, back] at hj
      split at hj <;> simpa [Nat.testBit_xor, Nat.testBit_two_pow, he] using hj
    simp [h j i hi hx]

theorem keepDiverse (r : J → Nat) (m : Nat) (h : covers r m) (hd : diverse r)
    (g : Gate) (fresh : m.testBit g.c = false) : diverse (back g ∘ r) := by
  intro i hi
  by_cases he : g.c = i
  · subst i
    obtain ⟨j,hj⟩ := hd g.t g.ht
    refine ⟨j, ?_⟩
    have hj' : (r j).testBit g.c = false := by
      cases e : (r j).testBit g.c with
      | false => rfl
      | true => have := h j g.c g.hc e; simp [fresh] at this
    simp [back, hj, hj']
  · obtain ⟨j,hj⟩ := hd i hi
    refine ⟨j, ?_⟩
    simp only [Function.comp_apply, back]
    split <;> simp [Nat.testBit_xor, Nat.testBit_two_pow, he, hj]

theorem reused (m c : Nat) (h : m.testBit c = true) : add m c = m := by
  apply Nat.eq_of_testBit_eq
  intro i
  by_cases e : c = i
  · subst i; simp [add, Nat.testBit_or, Nat.testBit_two_pow, h]
  · simp [add, Nat.testBit_or, Nat.testBit_two_pow, e]

def pull (gs : List Gate) (r : J → Nat) := fun j => gs.foldl (fun x g => back g x) (r j)

-- If each gate adds a wire, no new site can belong to every decoder.
theorem account (gs : List Gate) (r : J → Nat) (m : Nat)
    (hm : m ∈ masks) (h : covers r m) :
    ∃ u ∈ masks, covers (pull gs r) u ∧ wt u ≤ wt m + gs.length ∧
      (wt u = wt m + gs.length → diverse r → diverse (pull gs r)) := by
  induction gs generalizing r m with
  | nil => exact ⟨m, hm, h, by simp, fun _ d => d⟩
  | cons g gs ih =>
    obtain ⟨hv,hw⟩ := growth m hm g.c g.hc
    obtain ⟨u,hu,hc,hb,hd⟩ := ih _ _ hv (propagate r m h g)
    refine ⟨u,hu,hc,?_,?_⟩
    · simp only [List.length_cons]; omega
    · intro eq d
      simp only [List.length_cons] at eq
      change diverse (pull gs (back g ∘ r))
      apply hd (by omega)
      apply keepDiverse r m h d g
      cases e : m.testBit g.c with
      | false => rfl
      | true => rw [reused _ _ e] at hb; omega

theorem injective (gs : List Gate) (r : J → Nat) (h : distinct r) :
    distinct (pull gs r) := by
  induction gs generalizing r with
  | nil => exact h
  | cons g gs ih =>
    change distinct (pull gs (back g ∘ r))
    apply ih
    obtain ⟨i,j,ne⟩ := h
    refine ⟨i,j, fun e => ne ?_⟩
    have hh := congrArg (back g) e
    simpa only [Function.comp_apply, undo] using hh

theorem fitting (r : J → Nat) (m : Nat) (h : covers r m)
    (valid : ∀ j, r j ∈ raw) (j : J) : r j ∈ choices m := by
  apply List.mem_filter.mpr
  refine ⟨valid j, List.all_eq_true.mpr ?_⟩
  intro i hi
  cases e : (r j).testBit i <;> simp [*, h j i hi]

theorem intact (gs : List Gate) (r : J → Nat) (m : Nat)
    (hm : m ∈ masks) (h : covers r m) (valid : ∀ j, pull gs r j ∈ raw)
    (j : J) : 3 ≤ wt m + gs.length := by
  obtain ⟨u,hu,hc,hb,_⟩ := account gs r m hm h
  have g := geometry u hu
  simp only [shape, Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at g
  have mem := fitting _ u hc valid j
  rcases g.1.1 with e | e
  · simp [List.isEmpty_iff.mp e] at mem
  · omega

theorem protectedCost (gs : List Gate) (r : J → Nat) (m : Nat)
    (hm : m ∈ masks) (h : covers r m) (valid : ∀ j, pull gs r j ∈ raw)
    (diff : distinct r) (d : diverse r) : 6 ≤ wt m + gs.length := by
  obtain ⟨u,hu,hc,hb,hd⟩ := account gs r m hm h
  have g := geometry u hu
  simp only [shape, Bool.and_eq_true, Bool.or_eq_true, decide_eq_true_eq] at g
  have mem := fitting _ u hc valid
  have five : 5 ≤ wt u := by
    rcases g.1.2 with e | e
    · exact e
    · obtain ⟨i,j,ne⟩ := injective gs r diff
      exact False.elim (ne (beq_iff_eq.mp (List.all_eq_true.mp
        (List.all_eq_true.mp e _ (mem i)) _ (mem j))))
  rcases g.2 with e | e
  · omega
  · by_cases done : 6 ≤ wt m + gs.length
    · exact done
    obtain ⟨i,hi,all⟩ := List.any_eq_true.mp e
    obtain ⟨j,hj⟩ := hd (by omega) d i hi
    have := List.all_eq_true.mp all _ (mem j)
    simp [hj] at this

def price (m : Nat) :=
  (([2,3,6,2,5,4,3] : List Nat).zip sites).map
    (fun p => if m.testBit p.2 then p.1 else 0) |>.sum

def tariff (m : Nat) : Prop :=
  (wt m ≥ 1 → price m ≥ 2) ∧ (wt m ≥ 2 → price m ≥ 4) ∧
  (wt m ≥ 3 → price m ≥ 7) ∧ (wt m ≥ 4 → price m ≥ 10) ∧
  (wt m ≥ 5 → price m ≥ 14) ∧ (wt m ≥ 6 → price m ≥ 19) ∧
  ((choices m).isEmpty = false → price m ≥ 9)
instance (m : Nat) : Decidable (tariff m) := by unfold tariff; infer_instance

theorem prices : ∀ m ∈ masks, tariff m := by decide +kernel

-- Pareto bounds imply the lower price envelope for ANY nonnegative
-- relative gate price, including prices between integer units.
theorem nominalFront (gs : List Gate) (r : J → Nat) (m : Nat)
    (hm : m ∈ masks) (h : covers r m) (valid : ∀ j, pull gs r j ∈ raw)
    (j : J) (positive : wt m ≥ 1) :
    (2 ≤ gs.length ∧ 2 ≤ price m) ∨ (1 ≤ gs.length ∧ 4 ≤ price m) ∨ 9 ≤ price m := by
  have hz := prices m hm
  unfold tariff at hz
  have hc := intact gs r m hm h valid j
  cases gs with
  | nil =>
    have mem := fitting r m h valid j
    have hn : (choices m).isEmpty = false := by
      cases e : (choices m).isEmpty with
      | false => rfl
      | true => simp [List.isEmpty_iff.mp e] at mem
    exact Or.inr (Or.inr (hz.2.2.2.2.2.2 hn))
  | cons g gs =>
    simp only [List.length_cons] at hc ⊢
    omega

theorem robustFront (gs : List Gate) (r : J → Nat) (m : Nat)
    (hm : m ∈ masks) (h : covers r m) (valid : ∀ j, pull gs r j ∈ raw)
    (diff : distinct r) (d : diverse r) (two : wt m ≥ 2) :
    (4 ≤ gs.length ∧ 4 ≤ price m) ∨ (3 ≤ gs.length ∧ 7 ≤ price m) ∨
    (2 ≤ gs.length ∧ 10 ≤ price m) ∨ (1 ≤ gs.length ∧ 14 ≤ price m) ∨ 19 ≤ price m := by
  have hc := protectedCost gs r m hm h valid diff d
  have hz := prices m hm
  unfold tariff at hz
  omega

-- Actual detector masks and decoders. Circuit order is forward here.
structure Design where
  panel : Nat
  circuit : List Gate
  rows : List Nat

def verify (d : Design) (loss : Bool) : Bool :=
  d.rows != [] && masks.contains d.panel &&
  (d.rows.all fun r => masks.contains r && fits r d.panel &&
      raw.contains (d.circuit.reverse.foldl (fun x g => back g x) r)) &&
  (!loss || (sites.all fun i => d.rows.any fun r => !r.testBit i))

def bill (d : Design) := (d.circuit.length, price d.panel)
def nominal : List Design := [
  ⟨1, [⟨2,0,by decide,by decide,by decide⟩, ⟨1,0,by decide,by decide,by decide⟩], [1]⟩,
  ⟨9, [⟨4,0,by decide,by decide,by decide⟩], [9]⟩,
  ⟨25, [], [25]⟩]
def protectedDesigns : List Design := [
  ⟨9, [⟨4,3,by decide,by decide,by decide⟩, ⟨2,1,by decide,by decide,by decide⟩,
       ⟨0,3,by decide,by decide,by decide⟩, ⟨1,0,by decide,by decide,by decide⟩], [1,8]⟩,
  ⟨11, [⟨4,3,by decide,by decide,by decide⟩, ⟨2,1,by decide,by decide,by decide⟩,
        ⟨0,1,by decide,by decide,by decide⟩], [2,9]⟩,
  ⟨75, [⟨2,3,by decide,by decide,by decide⟩, ⟨2,0,by decide,by decide,by decide⟩], [3,72]⟩,
  ⟨107, [⟨5,0,by decide,by decide,by decide⟩], [42,65]⟩,
  ⟨123, [], [25,42,82]⟩]

theorem attained :
    nominal.all (fun d => verify d false) = true ∧
    nominal.map bill = [(2,2),(1,4),(0,9)] ∧
    protectedDesigns.all (fun d => verify d true) = true ∧
    protectedDesigns.map bill = [(4,4),(3,7),(2,10),(1,14),(0,19)] := by decide

-- Directly check the catalogue of raw separating parities. Comparing to
-- A word 1 alone forces odd dot product against every line difference.
def single := [1,2,4,8,16,32,64]
def doubles := single.flatMap fun i => (single.filter (i < ·)).map (i ||| ·)
def obs (errors : List Nat) :=
  (List.range 8).flatMap fun j => errors.map fun x =>
    (j%2)*85 ^^^ ((j/2)%2)*102 ^^^ (j/4)*120 ^^^ x
def syn (y : Nat) := (wt (y &&& 85))%2 + 2*((wt (y &&& 102))%2) + 4*((wt (y &&& 120))%2)
def parity (r y : Nat) := wt (r &&& y) % 2
def label (r y : Nat) := (parity r y + parity r (2 ^ (syn y - 1))) % 2

theorem forced :
    1 ∈ obs single ∧
    (∀ l ∈ raw, 1 ^^^ l ∈ obs doubles ∧ syn (1 ^^^ l) = syn 1) ∧
    (∀ x ∈ masks, (raw.all fun l => parity x l == 1) = raw.contains x) := by decide +kernel

theorem sufficient :
    ∀ x ∈ raw, (∀ a ∈ obs single, label x a = 0) ∧
               (∀ b ∈ obs doubles, label x b = 1) := by decide +kernel

#print axioms geometry
#print axioms intact
#print axioms protectedCost
#print axioms nominalFront
#print axioms robustFront
#print axioms attained
#print axioms forced
#print axioms sufficient
end Invention
