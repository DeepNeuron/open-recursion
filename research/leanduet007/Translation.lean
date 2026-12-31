import Std

/- LeanDuet VII. All references to a history mean the same public actions since reset.
   A private bit is a coordinate of the model state, not a second observation. -/
namespace Translation

abbrev View := Bool × Bool
abbrev Cell := Bool × Bool × Bool
abbrev Local := View × Bool
abbrev Pair := Bool × Bool
inductive Key | A | B | reset deriving DecidableEq
open Key
inductive History | start | push (w : History) (k : Key)
open History

def next (v : View) : Key → View
  | A => (v.2, !(v.1 ^^ v.2))
  | B => (!v.1, !v.2)
  | reset => (true, false)
def pStep (p : Bool) : Key → Bool
  | A => !p
  | B => p
  | reset => false
def qStep (q : Bool) : Key → Bool
  | A => true
  | B => !q
  | reset => false

-- Split the original VI cells into the public view and one private coordinate.
def view (x : Cell) : View := (x.1, x.2.1 ^^ x.2.2)
def orbit (x : Cell) : Local := (view x, !(x.1 ^^ x.2.2))
def echo (x : Cell) : Local := (view x, !(x.1 ^^ x.2.1))
def toO (z : Local) : Cell :=
  let s := !(z.1.1 ^^ z.2)
  (z.1.1, z.1.2 ^^ s, s)
def toE (z : Local) : Cell :=
  let r := !(z.1.1 ^^ z.2)
  (z.1.1, r, z.1.2 ^^ r)
def old (isOrbit : Bool) (x : Cell) : Key → Cell
  | A => if isOrbit then ((view x).2, x.2.2, !(x.1 ^^ x.2.1))
         else ((view x).2, (view x).2, !x.1)
  | B => (!x.1, x.2.1, !x.2.2)
  | reset => (true, false, false)

theorem coordinates (x : Cell) (z : Local) :
    (toO (orbit x) = x ∧ toE (echo x) = x) ∧
    (orbit (toO z) = z ∧ echo (toE z) = z) := by
  constructor
  · rcases x with ⟨l,r,s⟩; cases l <;> cases r <;> cases s <;> decide
  · rcases z with ⟨⟨l,h⟩,t⟩; cases l <;> cases h <;> cases t <;> decide

theorem transitions (x : Cell) (k : Key) :
    orbit (old true x k) = (next (view x) k, pStep (orbit x).2 k) ∧
    echo (old false x k) = (next (view x) k, qStep (echo x).2 k) := by
  rcases x with ⟨l,r,s⟩
  cases l <;> cases r <;> cases s <;> cases k <;> decide

def v : History → View
  | start => (true,false)
  | push w k => next (v w) k
def p : History → Bool
  | start => false
  | push w k => pStep (p w) k
def q : History → Bool
  | start => false
  | push w k => qStep (q w) k
def O (w : History) : Local := (v w, p w)
def E (w : History) : Local := (v w, q w)
def raw (i : Bool) : History → Cell
  | start => (true,false,false)
  | push w k => old i (raw i w) k

theorem recode (w : History) : orbit (raw true w) = O w ∧ echo (raw false w) = E w := by
  induction w with
  | start => exact ⟨rfl,rfl⟩
  | push w k ih =>
    have a := congrArg Prod.fst ih.1
    have b := congrArg Prod.fst ih.2
    change view (raw true w) = v w at a
    change view (raw false w) = v w at b
    simp only [raw, (transitions _ k).1, (transitions _ k).2, ih.1, ih.2, a, b]
    exact ⟨rfl,rfl⟩

-- A preparatory word for every combination of public and private facts.
def prepare : View → Bool → Bool → History
  | (false,false), true, true => (push start A)
  | (false,false), true, false => (push (push (push (push (push start A) B) A) A) B)
  | (false,true), false, true => (push start B)
  | (false,true), false, false => (push (push (push (push (push start B) A) B) A) B)
  | (false,true), true, true => (push (push (push (push start B) A) A) A)
  | (false,true), true, false => (push (push (push start B) A) B)
  | (false,false), false, true => (push (push (push start B) A) A)
  | (false,false), false, false => (push (push (push (push start A) B) A) B)
  | (true,false), false, false => start
  | (true,false), false, true => (push (push (push (push start B) A) B) A)
  | (true,true), true, false => (push (push start A) B)
  | (true,true), true, true => (push (push (push (push start A) B) A) A)
  | (true,true), false, false => (push (push (push (push start B) A) A) B)
  | (true,true), false, true => (push (push (push start A) B) A)
  | (true,false), true, false => (push (push (push (push (push start B) A) A) A) B)
  | (true,false), true, true => (push (push start B) A)

theorem full (a : View) (i j : Bool) :
    v (prepare a i j) = a ∧ p (prepare a i j) = i ∧ q (prepare a i j) = j := by
  rcases a with ⟨l,h⟩
  cases l <;> cases h <;> cases i <;> cases j <;> decide

-- Any common-valued claims must factor through the same public dictionary.
def Exact {C : Type} (f g : Local → C) := ∀ w, f (O w) = g (E w)
theorem dictionary {C : Type} (f g : Local → C) :
    Exact f g ↔ ∃ d : View → C, ∀ a i, f (a,i) = d a ∧ g (a,i) = d a := by
  constructor
  · intro h
    have all (a : View) (i j : Bool) : f (a,i) = g (a,j) := by
      obtain ⟨u,r,s⟩ := full a i j
      simpa only [O,E,u,r,s] using h (prepare a i j)
    exact ⟨fun a => g (a,false), fun a i =>
      ⟨all a i false, (all a i i).symm.trans (all a i false)⟩⟩
  · rintro ⟨d,h⟩ w
    exact (h (v w) (p w)).1.trans (h (v w) (q w)).2.symm

-- A decoder may use its own entire local state and the running tag.
def ToEcho {T : Type} (tag : History → T) :=
  ∃ d : Local → T → Local, ∀ w, d (O w) (tag w) = E w
def ToOrbit {T : Type} (tag : History → T) :=
  ∃ d : Local → T → Local, ∀ w, d (E w) (tag w) = O w
def Both {T : Type} (tag : History → T) := ToEcho tag ∧ ToOrbit tag

theorem one_way : ToEcho q ∧ ToOrbit p :=
  ⟨⟨fun z b => (z.1,b),fun _ => rfl⟩, ⟨fun z b => (z.1,b),fun _ => rfl⟩⟩

theorem clashes {T : Type} {tag : History → T} (x y : History) (e : tag x = tag y) :
    (ToEcho tag → O x = O y → E x = E y) ∧
    (ToOrbit tag → E x = E y → O x = O y) := by
  constructor
  · rintro ⟨d,h⟩ eq
    rw [← h x, ← h y, eq, e]
  · rintro ⟨d,h⟩ eq
    rw [← h x, ← h y, eq, e]

theorem directional_min {T : Type} {tag : History → T} (h : ToEcho tag ∨ ToOrbit tag) :
    ∃ i j : T, i ≠ j := by
  let a := push start A
  let b := push (push (push start B) A) A
  let c := push (push (push (push a B) A) A) B
  rcases h with l|r
  · exact ⟨tag a, tag c, fun e => (by decide : E a ≠ E c) ((clashes a c e).1 l rfl)⟩
  · exact ⟨tag a, tag b, fun e => (by decide : O a ≠ O b) ((clashes a b e).2 r rfl)⟩

-- Public updates may even see both public signatures surrounding the action.
def Public {T : Type} (tag : History → T) :=
  ∃ step : T → View → Key → View → T,
    ∀ w k, tag (push w k) = step (tag w) (v w) k (v (push w k))
theorem directional_public : Public p ∧ Public q :=
  ⟨⟨fun t _ k _ => pStep t k, fun _ _ => rfl⟩,
   ⟨fun t _ k _ => qStep t k, fun _ _ => rfl⟩⟩

def shared (w : History) : Pair := (p w, q w)
theorem four_suffice : Public shared ∧ Both shared :=
  ⟨⟨fun b _ k _ => (pStep b.1 k, qStep b.2 k), fun _ _ => rfl⟩,
   ⟨fun z b => (z.1,b.2), fun _ => rfl⟩, ⟨fun z b => (z.1,b.1), fun _ => rfl⟩⟩

-- After A, Echo forgets q and Orbit reversibly flips p.
theorem rigid {T : Type} {tag : History → T} (pub : Public tag) (ok : Both tag)
    (x y : History) (a : v x = v y) (e : tag x = tag y) : shared x = shared y := by
  obtain ⟨step,rule⟩ := pub
  have b : v (push x A) = v (push y A) := congrArg (fun z => next z A) a
  have ee : E (push x A) = E (push y A) := Prod.ext b rfl
  have eq : tag (push x A) = tag (push y A) := by rw [rule,rule,e,a,b]
  have oo := (clashes _ _ eq).2 ok.2 ee
  have pp : p x = p y := by simpa [O,p,pStep] using congrArg Prod.snd oo
  have yy := (clashes _ _ e).1 ok.1 (Prod.ext a pp)
  exact Prod.ext pp (show q x = q y from congrArg Prod.snd yy)

-- Disclosure corollary. An observer who knows the protocol, view and
-- shared tag can recover BOTH private coordinates, without either local state.
theorem disclosure {T : Type} {tag : History → T} (pub : Public tag) (ok : Both tag) :
    ∃ readBoth : View → T → Pair, ∀ w, readBoth (v w) (tag w) = shared w := by
  classical
  let witness (a : View) (t : T) := ∃ w, v w = a ∧ tag w = t
  refine ⟨fun a t => if h : witness a t then shared (Classical.choose h)
                      else (false,false), ?_⟩
  intro w
  have h : witness (v w) (tag w) := ⟨w,rfl,rfl⟩
  simp only [dif_pos h]
  exact rigid pub ok _ _ (Classical.choose_spec h).1 (Classical.choose_spec h).2

-- Four different tag values are required within EVERY public class.
theorem four_required {T : Type} {tag : History → T} (pub : Public tag) (ok : Both tag)
    (a : View) : ∃ f : Pair → T, ∀ i j, f i = f j → i = j := by
  refine ⟨fun b => tag (prepare a b.1 b.2), ?_⟩
  rintro ⟨i,j⟩ ⟨k,l⟩ eq
  obtain ⟨u,r,s⟩ := full a i j
  obtain ⟨u',r',s'⟩ := full a k l
  have h := rigid pub ok _ _ (u.trans u'.symm) eq
  simpa only [shared,r,s,r',s'] using h

-- Private access changes the answer. A single bit suffices, but its
-- update after A needs the previous private p (or q together with delta).
def delta (w : History) := p w ^^ q w
def assisted (b : Bool) (z : Local) : Key → Bool
  | A => z.2
  | B => !b
  | reset => false
theorem private_update (w : History) (k : Key) :
    delta (push w k) = assisted (delta w) (O w) k := by
  cases k <;> cases h : p w <;> cases j : q w <;> simp [delta,p,q,pStep,qStep,assisted,O,h,j]

theorem private_both : Both delta := by
  have h (w : History) : (p w ^^ delta w) = q w ∧ (q w ^^ delta w) = p w := by
    unfold delta
    cases p w <;> cases q w <;> decide
  exact ⟨⟨fun z b => (z.1,z.2 ^^ b), fun w => Prod.ext rfl (h w).1⟩,
         ⟨fun z b => (z.1,z.2 ^^ b), fun w => Prod.ext rfl (h w).2⟩⟩

theorem private_ambiguity (a : View) (b : Bool) :
    ∃ x y, v x = a ∧ v y = a ∧ delta x = b ∧ delta y = b ∧
      p x ≠ p y ∧ q x ≠ q y := by
  obtain ⟨u,r,s⟩ := full a false b
  obtain ⟨u',r',s'⟩ := full a true (!b)
  refine ⟨prepare a false b, prepare a true (!b), u, u', ?_⟩
  simp only [delta,r,s,r',s']
  cases b <;> decide

-- Two consecutive records straddling A defeat snapshot ambiguity.
theorem two_records (w : History) :
    (delta (push w A), delta w ^^ delta (push w A)) = shared w := by
  rw [private_update]
  change (p w, (p w ^^ q w) ^^ p w) = (p w, q w)
  cases p w <;> cases q w <;> decide

/- BRIDGE and CYBERAN. The receiving state need not settle a submitted glyph.
   Preserve the set of possible answers. An empty set is a separate failure. -/
namespace Bridge
variable {X Y : Type}
def Possible (read : X → Y) (claim : X → Bool) (y : Y) (b : Bool) :=
  ∃ x, read x = y ∧ claim x = b
def Mixed (read : X → Y) (claim : X → Bool) (y : Y) :=
  Possible read claim y true ∧ Possible read claim y false
def Settled (read : X → Y) (claim : X → Bool) (y : Y) (b : Bool) :=
  Possible read claim y b ∧ ¬ Possible read claim y (!b)

-- Any lossless set-valued relay must contain every answer in Possible.
theorem least_lossless (read : X → Y) (claim : X → Bool) (relay : Y → Bool → Prop) :
    (∀ x, relay (read x) (claim x)) ↔
      (∀ y b, Possible read claim y b → relay y b) := by
  constructor
  · rintro h _ _ ⟨x,rfl,rfl⟩
    exact h x
  · exact fun h x => h _ _ ⟨x,rfl,rfl⟩

theorem settled_sound {read : X → Y} {claim : X → Bool} {b : Bool} {x : X}
    (h : Settled read claim (read x) b) : claim x = b := by
  by_cases e : claim x = b
  · exact e
  · exact False.elim (h.2 ⟨x,rfl,by cases b <;> cases c : claim x <;> simp_all⟩)

theorem no_guess {read : X → Y} {claim : X → Bool} {y : Y}
    (h : Mixed read claim y) (guess : Y → Bool) :
    ∃ x, read x = y ∧ claim x ≠ guess y := by
  obtain ⟨i,u,s⟩ := h.1
  obtain ⟨j,w,t⟩ := h.2
  cases g : guess y
  · exact ⟨i,u,by simp [s]⟩
  · exact ⟨j,w,by simp [t]⟩

-- A more informative record can narrow possibilities without losing the truth.
theorem refine {Z : Type} (rich : X → Z) (forget : Z → Y) (claim : X → Bool)
    (z : Z) (b : Bool) (h : Possible rich claim z b) :
    Possible (forget ∘ rich) claim (forget z) b := by
  obtain ⟨x,rfl,e⟩ := h
  exact ⟨x,rfl,e⟩

-- A two-sided disagreement needs both witnesses on the record. The presence
-- of even one retained counterexample defeats a unanimous verdict.
theorem dissent {claim : X → Bool} {kept : X → Prop} {b : Bool}
    (counter : ∃ x, kept x ∧ claim x ≠ b) : ¬ (∀ x, kept x → claim x = b) := by
  obtain ⟨x,u,h⟩ := counter
  exact fun all => h (all x u)

theorem local_ambiguity (z : Local) : Mixed E p z ∧ Mixed O q z := by
  rcases z with ⟨a,t⟩
  have u (i : Bool) : Possible E p (a,t) i := by
    obtain ⟨r,s,h⟩ := full a i t
    exact ⟨prepare a i t, Prod.ext r h, s⟩
  have w (i : Bool) : Possible O q (a,t) i := by
    obtain ⟨r,s,h⟩ := full a t i
    exact ⟨prepare a t i, Prod.ext r s, h⟩
  exact ⟨⟨u true,u false⟩,⟨w true,w false⟩⟩

theorem repair {T : Type} {tag : History → T} (ok : ToOrbit tag)
    (glyph : Local → Bool) (w : History) :
    Settled (fun x => (E x, tag x)) (fun x => glyph (O x))
      (E w,tag w) (glyph (O w)) := by
  refine ⟨⟨w,rfl,rfl⟩,?_⟩
  rintro ⟨x,h,bad⟩
  obtain ⟨e,t⟩ := Prod.mk.inj h
  have eq := (clashes x w t).2 ok e
  change glyph (O x) = !(glyph (O w)) at bad
  rw [eq] at bad
  cases hval : glyph (O w) <;> simp [hval] at bad

-- A concrete deletion makes the surviving account look unanimous.
def first := push start A
def other := push (push (push start B) A) A
theorem selective_record :
    E first = E other ∧ p first ≠ p other ∧
    (∀ w, w = first → p w = true) ∧ ¬ (∀ w, E w = E first → p w = true) := by
  exact ⟨rfl, by decide, by rintro w rfl; rfl,
    fun h => (by decide : p other ≠ true) (h other rfl)⟩
end Bridge
end Translation
#print axioms Translation.coordinates
#print axioms Translation.transitions
#print axioms Translation.recode
#print axioms Translation.full
#print axioms Translation.dictionary
#print axioms Translation.one_way
#print axioms Translation.clashes
#print axioms Translation.directional_min
#print axioms Translation.four_suffice
#print axioms Translation.rigid
#print axioms Translation.disclosure
#print axioms Translation.four_required
#print axioms Translation.private_update
#print axioms Translation.private_both
#print axioms Translation.private_ambiguity
#print axioms Translation.Bridge.least_lossless
#print axioms Translation.Bridge.settled_sound
#print axioms Translation.Bridge.no_guess
#print axioms Translation.Bridge.refine
#print axioms Translation.Bridge.dissent
#print axioms Translation.Bridge.local_ambiguity
#print axioms Translation.Bridge.repair
#print axioms Translation.Bridge.selective_record
#print axioms Translation.two_records
#print axioms Translation.directional_public

/- Supplement. The native languages can even be disjoint types.
   An edge records admissible co-reference under a declared scope. -/
namespace Translation.Contact
variable {X Y C : Type}
inductive Path (R : X → Y → Prop) : X ⊕ Y → X ⊕ Y → Prop
  | stay (i) : Path R i i
  | edge (x y) : R x y → Path R (.inl x) (.inr y)
  | back {i j} : Path R i j → Path R j i
  | join {i j k} : Path R i j → Path R j k → Path R i k

theorem glue (R : X → Y → Prop) (f : X → C) (g : Y → C) :
    (∀ x y, R x y → f x = g y) ↔
    ∀ i j, Path R i j → Sum.elim f g i = Sum.elim f g j := by
  constructor
  · intro h i j walk
    induction walk with
    | stay => rfl
    | edge x y a => exact h x y a
    | back _ ih => exact ih.symm
    | join _ _ ih jh => exact ih.trans jh
  · exact fun h x y a => h _ _ (.edge x y a)

-- No grounds for excluding any pairing, as distinct from an empty record.
theorem unconstrained (f : X → C) (g : Y → C) (a : X) (b : Y)
    (h : ∀ x y, f x = g y) : (∀ x, f x = f a) ∧ (∀ y, g y = f a) :=
  ⟨fun x => (h x b).trans (h a b).symm, fun y => (h a y).symm⟩

-- One can transport a consequence even when the entire native report collides.
theorem consequence : (∀ w, (O w).1 = (E w).1) ∧
    ¬ (∃ d : Local → Local, ∀ w, d (E w) = O w) := by
  refine ⟨fun _ => rfl, ?_⟩
  rintro ⟨d,h⟩
  have bad : O Bridge.first = O Bridge.other := (h Bridge.first).symm.trans
    ((congrArg d Bridge.selective_record.1).trans (h Bridge.other))
  exact Bridge.selective_record.2.1 (congrArg Prod.snd bad)

-- Test on a prepared copy of the SOURCE, with VI's calibrated coupling.
def couple (x : Cell) : Cell := (x.1, (view x).2, x.2.2)
def probe (x : Cell) := (old true (couple x) Key.A).1
theorem separate (a : View) (i : Bool) :
    probe (toO (a,i)) ≠ probe (toO (a,!i)) ∧
    probe (toE (a,i)) ≠ probe (toE (a,!i)) := by
  rcases a with ⟨l,h⟩
  cases l <;> cases h <;> cases i <;> decide
end Translation.Contact
#print axioms Translation.Contact.glue
#print axioms Translation.Contact.unconstrained
#print axioms Translation.Contact.consequence
#print axioms Translation.Contact.separate
