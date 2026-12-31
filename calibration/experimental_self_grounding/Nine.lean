import Std

/-! Exact three-by-three calibration. One off-nominal actuator,
one off-nominal sensor and one arbitrary cell may coexist. -/
namespace Grounding.Nine

abbrev Port := Fin 3
abbrev Cell := Port × Port

structure World where
  medium : Int
  drive : Port → Int
  sensor : Port → Int

def predicts (w : World) (p : Cell) := w.medium + w.drive p.1 + w.sensor p.2

def explains (seen : Cell → Prop) (y : Cell → Int) (w : World) :=
  ∃ i j : Port, ∃ e : Cell,
    (∀ a, a ≠ i → w.drive a = 0) ∧
    (∀ b, b ≠ j → w.sensor b = 0) ∧
    ∀ p, seen p → p ≠ e → predicts w p = y p

def identifies (seen : Cell → Prop) :=
  ∀ y w z, explains seen y w → explains seen y z → w = z

theorem spare : ∀ i j : Port, ∃ k : Port, k ≠ i ∧ k ≠ j := by
  unfold Port
  intro i j
  by_cases h : i = 0 ∨ j = 0
  · by_cases t : i = 1 ∨ j = 1
    · exact ⟨2,by omega,by omega⟩
    · exact ⟨1,by omega,by omega⟩
  · exact ⟨0,by omega,by omega⟩

theorem sufficient {seen : Cell → Prop} (all : ∀ p, seen p) : identifies seen := by
  rintro y w z ⟨i,j,e,ai,sj,ok⟩ ⟨l,m,f,al,sm,good⟩
  obtain ⟨row,re,rf⟩ := spare e.1 f.1
  obtain ⟨col,ce,cf⟩ := spare e.2 f.2
  obtain ⟨a,ha,hb⟩ := spare i l
  obtain ⟨b,hc,hd⟩ := spare j m
  have equal (p : Cell) (ne : p ≠ e) (nf : p ≠ f) : predicts w p = predicts z p :=
    (ok p (all p) ne).trans (good p (all p) nf).symm
  have horizontal (q : Port) :
      w.medium + w.drive row + w.sensor q = z.medium + z.drive row + z.sensor q :=
    equal (row,q) (fun h => re (congrArg Prod.fst h)) (fun h => rf (congrArg Prod.fst h))
  have vertical (q : Port) :
      w.medium + w.drive q + w.sensor col = z.medium + z.drive q + z.sensor col :=
    equal (q,col) (fun h => ce (congrArg Prod.snd h)) (fun h => cf (congrArg Prod.snd h))
  have base := horizontal b
  rw [sj _ hc,sm _ hd] at base
  have sameS (q) : w.sensor q = z.sensor q := by have := horizontal q; omega
  have cross := vertical a
  rw [ai _ ha,al _ hb,sameS] at cross
  have sameH : w.medium = z.medium := by omega
  have sameA (q) : w.drive q = z.drive q := by
    have h := vertical q
    rw [sameS,sameH] at h
    omega
  have := funext sameS
  have := funext sameA
  cases w
  cases z
  simp_all

theorem necessary {seen : Cell → Prop} (unique : identifies seen) (p : Cell) : seen p := by
  classical
  apply Classical.byContradiction
  intro missing
  obtain ⟨j,jp,_⟩ := spare p.2 p.2
  obtain ⟨k,kp,kj⟩ := spare p.2 j
  have cover : ∀ x a b c : Port, a ≠ b → c ≠ b → c ≠ a →
      x = a ∨ x = b ∨ x = c := by unfold Port; intros; omega
  let zero : World := ⟨0,fun _ => 0,fun _ => 0⟩
  let one : World := ⟨0,fun i => if i = p.1 then 1 else 0,fun _ => 0⟩
  let y := fun q : Cell => if q = (p.1,j) then (1 : Int) else 0
  have h : explains seen y zero := by
    refine ⟨0,0,(p.1,j),fun _ _ => rfl,fun _ _ => rfl,?_⟩
    intro q _ ne
    simp [predicts,zero,y,ne]
  have g : explains seen y one := by
    refine ⟨p.1,0,(p.1,k),fun i hi => if_neg hi,fun _ _ => rfl,?_⟩
    rintro ⟨x,t⟩ obs ne
    by_cases eq : x = p.1
    · subst x
      rcases cover t j p.2 k jp kp kj with rfl|rfl|rfl
      · simp [predicts,one,y]
      · exact False.elim (missing obs)
      · exact False.elim (ne rfl)
    · simp [predicts,one,y,eq]
  have eq := congrArg (fun w => w.drive p.1) (unique y zero one h g)
  simp [zero,one] at eq

theorem nine_iff (seen : Cell → Prop) : identifies seen ↔ ∀ p, seen p :=
  ⟨necessary,sufficient⟩

end Grounding.Nine
#print axioms Grounding.Nine.nine_iff
