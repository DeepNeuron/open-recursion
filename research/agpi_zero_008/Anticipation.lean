import Std
namespace Anticipation

abbrev W := Bool × Bool × Bool × Bool
abbrev Goal := W → Bool
def bs := [false,true]
def worlds : List W :=
  bs.flatMap fun a => bs.flatMap fun b => bs.flatMap fun c => bs.map fun d => (a,b,c,d)
theorem every (w : W) : w ∈ worlds := by
  rcases w with ⟨a,b,c,d⟩
  cases a <;> cases b <;> cases c <;> cases d <;> decide
theorem distinct : worlds.Nodup := by decide

-- The 10 possible one-read programs. Reading column 0 costs nothing.
abbrev Program := Fin 5 × Bool
def programs : List Program :=
  [0,1,2,3,4].flatMap fun i => bs.map (fun b => (i,b))
def run (p : Program) (w : W) : Bool :=
  let (a,b,c,d) := w
  let v := match p.1.val with
    | 0 => false
    | 1 => a
    | 2 => b
    | 3 => c
    | _ => d
  v ^^ p.2

def Exact {L : Type} (store : W → L) :=
  ∀ (g : Goal) (m : L), ∃ p ∈ programs, ∀ w, store w = m → run p w = g w

theorem capacity {α : Type} (xs ys : List α) (nd : xs.Nodup) (sub : xs ⊆ ys) :
    xs.length ≤ ys.length := by
  classical
  induction xs generalizing ys with
  | nil => simp
  | cons x xs ih =>
    obtain ⟨away, tail⟩ := List.nodup_cons.mp nd
    have here : x ∈ ys := sub (by simp)
    have small : xs ⊆ ys.erase x := by
      intro z hz
      have ne : z ≠ x := fun e => away (e ▸ hz)
      exact (List.mem_erase_of_ne ne).mpr (sub (by simp [hz]))
    have bound := ih _ tail small
    rw [List.length_erase_of_mem here] at bound
    have : 0 < ys.length := List.length_pos_of_mem here
    simp only [List.length_cons]
    omega

-- Four worlds could be labelled 16 ways, yet one read induces at most ten.
theorem noFour {L : Type} (store : W → L) (ok : Exact store)
    (a b c d : W) (m : L) (ha : store a = m) (hb : store b = m)
    (hc : store c = m) (hd : store d = m) (nd : [a,b,c,d].Nodup) : False := by
  let results := programs.map fun p => (run p a,run p b,run p c,run p d)
  have sub : worlds ⊆ results := by
    intro z _
    rcases z with ⟨r,s,t,u⟩
    let g : Goal := fun w => if w = a then r else if w = b then s else if w = c then t else u
    obtain ⟨p,hp,h⟩ := ok g m
    apply List.mem_map.mpr
    refine ⟨p,hp,?_⟩
    simp only [List.nodup_cons,List.mem_cons,List.not_mem_nil,or_false,not_or] at nd
    obtain ⟨⟨ab,ac,ad⟩,⟨bc,bd⟩,cd,_⟩ := nd
    simp [h a ha,h b hb,h c hc,h d hd,g,Ne.symm ab,Ne.symm ac,Ne.symm ad,
          Ne.symm bc,Ne.symm bd,Ne.symm cd]
  have h := capacity _ _ distinct sub
  rw [show worlds.length = 16 by rfl, show results.length = 10 by rfl] at h
  omega

theorem small {L : Type} (store : W → L) (ok : Exact store) (m : L)
    (xs : List W) (nd : xs.Nodup) (all : ∀ x ∈ xs, store x = m) : xs.length ≤ 3 := by
  match xs with
  | [] | [_] | [_,_] | [_,_,_] => simp
  | a :: b :: c :: d :: rest =>
    exact False.elim (noFour store ok a b c d m (all _ (by simp)) (all _ (by simp))
      (all _ (by simp)) (all _ (by simp)) (by exact (show (List.take 4 (a :: b :: c :: d :: rest)).Nodup from nd.take)))

theorem lower {n : Nat} (store : W → Fin n) (ok : Exact store) : 6 ≤ n := by
  let cell := fun m => worlds.filter fun w => store w == m
  have bound (ls : List (Fin n)) : (ls.flatMap cell).length ≤ 3 * ls.length := by
    induction ls with
    | nil => simp
    | cons m ms ih =>
      have h : (cell m).length ≤ 3 := small store ok m _ (List.filter_sublist.nodup distinct)
        (fun _ hx => eq_of_beq (List.mem_filter.mp hx).2)
      rw [List.flatMap_cons,List.length_append,List.length_cons]
      omega
  let labels := List.ofFn (fun m : Fin n => m)
  have covers : worlds ⊆ labels.flatMap cell := by
    intro w hw
    exact List.mem_flatMap.mpr ⟨store w, List.mem_ofFn.mpr ⟨_,rfl⟩,
      List.mem_filter.mpr ⟨hw,by simp⟩⟩
  have a := capacity _ _ distinct covers
  have b := bound labels
  rw [show worlds.length = 16 by rfl] at a
  rw [show labels.length = n by simp [labels]] at b
  omega

def old : W → Bool × Bool
  | (a,b,c,d) => (a ^^ b ^^ c,d)
def flag : W → Bool
  | (a,b,_,_) => !a && !b

theorem expiry {L : Type} (replay : Bool × Bool → L) : ¬ Exact (replay ∘ old) := by
  intro h
  exact noFour _ h (false,false,false,false) (false,true,true,false)
    (true,false,true,false) (true,true,false,false) (replay (false,false))
    rfl rfl rfl rfl (by decide)

-- Two readings with the same temporary flag can be consolidated without
-- revisiting the original profile. The goal is revealed only after this step.
def consolidate (m : Bool × Bool) (tag : Bool) : Fin 6 :=
  if tag then (if m.2 then 5 else 4) else
    if m.1 then (if m.2 then 3 else 2) else (if m.2 then 1 else 0)
def store6 (w : W) := consolidate (old w) (flag w)

def triple (p x y z : Bool) : Program :=
  if x = y ∧ y = z then (0,x)
  else if y = z then (1,x)
  else if x = z then (2,y)
  else (3,p ^^ z)

def tripleFor (g : Goal) (p d : Bool) :=
  triple p (g (false,true,!p,d)) (g (true,false,!p,d)) (g (true,true,p,d))

def pairFor (g : Goal) (d : Bool) : Program :=
  let x := g (false,false,false,d)
  let y := g (false,false,true,d)
  if x = y then (0,x) else (3,x)

def choose (g : Goal) (m : Fin 6) :=
  match m.val with
  | 0 => tripleFor g false false
  | 1 => tripleFor g false true
  | 2 => tripleFor g true false
  | 3 => tripleFor g true true
  | 4 => pairFor g false
  | _ => pairFor g true

theorem tripleOK (p d x y z : Bool) :
    run (triple p x y z) (false,true,!p,d) = x ∧
    run (triple p x y z) (true,false,!p,d) = y ∧
    run (triple p x y z) (true,true,p,d) = z := by
  cases p <;> cases d <;> cases x <;> cases y <;> cases z <;> decide

theorem pairOK (g : Goal) (c d : Bool) :
    run (pairFor g d) (false,false,c,d) = g (false,false,c,d) := by
  cases c <;> unfold pairFor <;>
    cases x : g (false,false,false,d) <;> cases y : g (false,false,true,d) <;> rfl

theorem valid (p : Program) : p ∈ programs := by
  rcases p with ⟨⟨i,h⟩,b⟩
  match i with
  | 0 | 1 | 2 | 3 | 4 => cases b <;> decide +revert
  | k+5 => omega

theorem works (g : Goal) (w : W) : run (choose g (store6 w)) w = g w := by
  rcases w with ⟨a,b,c,d⟩
  cases a <;> cases b
  · cases c <;> cases d <;> exact pairOK _ _ _
  · have h := (tripleOK (!c) d (g (false,true,c,d)) (g (true,false,c,d))
      (g (true,true,!c,d))).1
    cases c <;> cases d <;> exact h
  · have h := (tripleOK (!c) d (g (false,true,c,d)) (g (true,false,c,d))
      (g (true,true,!c,d))).2.1
    cases c <;> cases d <;> exact h
  · have h := (tripleOK c d (g (false,true,!c,d)) (g (true,false,!c,d))
      (g (true,true,c,d))).2.2
    cases c <;> cases d <;> exact h

theorem universal : Exact store6 := by
  intro g m
  exact ⟨choose g m, valid _, fun w eq => eq ▸ works g w⟩

#print axioms lower
#print axioms expiry
#print axioms universal
end Anticipation

namespace Anticipation
-- With no more observations available, every distinct pair must be
-- separated. A singleton goal witnesses any collision.
theorem afterLastRead {L : Type} (state : W → L) (labels : List L)
    (cover : ∀ w, state w ∈ labels)
    (ready : ∀ g : Goal, ∃ d : L → Bool, ∀ w, d (state w) = g w) :
    16 ≤ labels.length := by
  have inj (x y) (h : state x = state y) : x = y := by
    obtain ⟨d,hd⟩ := ready (fun w => decide (x = w))
    have e := (hd x).symm.trans (by rw [h,hd])
    simpa using e
  have nd : (worlds.map state).Nodup :=
    List.pairwise_map.mpr (distinct.imp fun h e => h (inj _ _ e))
  have count := capacity _ labels nd (by
    intro m hm
    obtain ⟨w,_,rfl⟩ := List.mem_map.mp hm
    exact cover w)
  rw [List.length_map,show worlds.length = 16 by rfl] at count
  exact count

-- Even an arbitrary additional bit, if obtained before the goal,
-- cannot bring the initial alphabet below eight.
theorem premature {n : Nat} (s : W → Fin n) (early : W → Bool)
    (ready : ∀ g : Goal, ∃ d : Fin n × Bool → Bool, ∀ w, d (s w,early w) = g w) :
    8 ≤ n := by
  let extend := fun (m : Fin n) => [(m,false),(m,true)]
  let ls := List.ofFn (fun m : Fin n => m)
  have count := afterLastRead (fun w => (s w,early w)) (ls.flatMap extend) (by
    intro w
    refine List.mem_flatMap.mpr ⟨s w,List.mem_ofFn.mpr ⟨_,rfl⟩,?_⟩
    cases early w <;> simp [extend]) ready
  have len (l : List (Fin n)) : (l.flatMap extend).length = 2*l.length := by
    induction l with
    | nil => rfl
    | cons a xs ih => rw [List.flatMap_cons,List.length_append,ih,
        show (extend a).length = 2 by rfl,List.length_cons]; omega
  rw [len, show ls.length = n by simp [ls]] at count
  omega

-- A predicate on history (e.g. whether one old report was wrong) is
-- outside Goal if distinct histories map to the very same profile.
theorem beyond {H : Type} (profile : H → W) (ask : H → Bool) (a b : H)
    (same : profile a = profile b) (opposite : ask a ≠ ask b) :
    ¬ ∃ d : Goal, ∀ h, d (profile h) = ask h := by
  rintro ⟨d,ok⟩
  exact opposite ((ok a).symm.trans (by rw [same,ok]))

#print axioms afterLastRead
#print axioms premature
#print axioms beyond
end Anticipation
