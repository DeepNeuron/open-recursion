import Paths

namespace Grounding
variable {V E : Type} (G : Network V E)

def reading (x : V → Int) (e : E) := x (G.left e) - x (G.right e)

def fits (y : E → Int) (x : V → Int) (bad : E → Prop) :=
  G.allowed bad ∧ ∀ e, ¬bad e →
    reading G x e ≤ y e + (G.radius e : Int) ∧
    y e ≤ reading G x e + (G.radius e : Int)

/-- Uniform over records, pairs of admissible explanations and their fault sets. -/
def bounded (u v : V) (width : Nat) :=
  ∀ y x z a b, fits G y x a → fits G y z b →
    (x v - x u) - (z v - z u) ≤ (width : Int)

def robust (u v : V) (budget : Nat) :=
  ∀ a b, G.allowed a → G.allowed b → Path G a b u v budget

variable {G} {u v : V} {a b : E → Prop} {x z : V → Int} {y : E → Int}

theorem propagate (hx : fits G y x a) (hz : fits G y z b) {k : Nat}
    (p : Path G a b u v k) :
    (x v - x u) - (z v - z u) ≤ 2*(k : Int) := by
  induction p with
  | start => omega
  | forward e ok _ ih =>
    have h := hx.2 e ok.1
    have g := hz.2 e ok.2
    unfold reading at *
    omega
  | backward e ok _ ih =>
    have h := hx.2 e ok.1
    have g := hz.2 e ok.2
    unfold reading at *
    omega

/-- The two runs agree exactly on the transcript. On shared good edges
zero lies between their opposite predictions, within each error bar. -/
theorem obstruction (ha : G.allowed a) (hb : G.allowed b) {k : Nat}
    (miss : ¬ Path G a b u v k) :
    ∃ y x z, fits G y x a ∧ fits G y z b ∧
      (x v - x u) - (z v - z u) = 2*((k : Int)+1) := by
  classical
  obtain ⟨w,wu,wv,lipschitz⟩ := potential miss
  let y := fun e => if a e then -reading G w e else if b e then reading G w e else 0
  refine ⟨y,w,fun i => -w i,⟨ha,?_⟩,⟨hb,?_⟩,?_⟩
  · intro e ea
    by_cases eb : b e
    · simp [y,ea,eb]; omega
    · have h := lipschitz e ⟨ea,eb⟩
      simp only [y,if_neg ea,if_neg eb,reading]
      omega
  · intro e eb
    by_cases ea : a e
    · simp only [y,if_pos ea,reading]
      omega
    · have h := lipschitz e ⟨ea,eb⟩
      simp only [y,if_neg ea,if_neg eb,reading]
      omega
  · dsimp only
    omega

/-- Sharp for every integer width, including odd widths, zero radii,
arbitrary allowed fault families and disconnected networks. -/
theorem diameter_iff (G : Network V E) (u v : V) (width : Nat) :
    bounded G u v width ↔ robust G u v (width / 2) := by
  constructor
  · intro bound a b ha hb
    apply Classical.byContradiction
    intro miss
    obtain ⟨obs,p,q,hp,hq,gap⟩ := obstruction ha hb miss
    have := bound obs p q a b hp hq
    omega
  · intro h obs p q c d hp hq
    have := propagate hp hq (h c d hp.1 hq.1)
    omega

theorem exact_iff (G : Network V E) (u v : V) :
    (∀ obs p q c d, fits G obs p c → fits G obs q d →
      p v - p u = q v - q u) ↔ robust G u v 0 := by
  rw [← show 0 / 2 = (0 : Nat) from rfl, ← diameter_iff]
  constructor
  · intro h obs p q c d hp hq
    have := h obs p q c d hp hq
    omega
  · intro h obs p q c d hp hq
    have := h obs p q c d hp hq
    have := h obs q p d c hq hp
    omega

end Grounding
#print axioms Grounding.diameter_iff
#print axioms Grounding.exact_iff
