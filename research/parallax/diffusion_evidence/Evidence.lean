import Governance

/- PARALLAX II. Identification under partial observation.
   The target is a model output. No theorem certifies the physical inputs. -/
namespace DiffusionEvidence
open GovernanceValue

variable {W R : Type}

/-- A record may be compatible with several worlds. Include all possible
    outputs, including failure and missingness. No probability assumptions. -/
def Identifies (possible : W → R → Prop) (target : W → Nat) : Prop :=
  ∃ decode : R → Nat, ∀ w r, possible w r → decode r = target w

/-- Every cross-target pair must have disjoint supports. Unobserved
    records can default to zero. This is an existence theorem. -/
theorem support_iff (possible : W → R → Prop) (target : W → Nat) :
    Identifies possible target ↔
      ∀ x y, target x ≠ target y → ∀ r, possible x r → ¬ possible y r := by
  constructor
  · rintro ⟨f,h⟩ x y diff r hx hy
    exact diff ((h x r hx).symm.trans (h y r hy))
  · intro sep
    classical
    refine ⟨fun r => if h : ∃ w, possible w r then target h.choose else 0, ?_⟩
    intro w r hw
    have h : ∃ x, possible x r := ⟨w,hw⟩
    dsimp only
    rw [dif_pos h]
    exact Classical.byContradiction fun ne => sep _ _ ne r h.choose_spec hw

/-- An arbitrary deterministic observation identifies the target precisely
    when every pair with different targets gives different records. -/
theorem deterministic_iff (obs : W → R) (target : W → Nat) :
    (∃ f : R → Nat, ∀ w, f (obs w) = target w) ↔
      ∀ x y, target x ≠ target y → obs x ≠ obs y := by
  constructor
  · rintro ⟨f,h⟩ x y ne e
    exact ne ((h x).symm.trans ((congrArg f e).trans (h y)))
  · intro sep
    obtain ⟨f,h⟩ := (support_iff (fun w r => obs w = r) target).mpr
      (fun x y ne _ hx hy => sep x y ne (hx.trans hy.symm))
    exact ⟨f,fun w => h w _ rfl⟩

/-- Reformatting or duplicating an indistinguishable record cannot help. -/
theorem no_postprocessing {S : Type} (obs : W → R) (post : R → S)
    (target : W → Nat) {x y : W} (same : obs x = obs y) (ne : target x ≠ target y) :
    ¬ ∃ f : S → Nat, ∀ w, f (post (obs w)) = target w :=
  fun h => (deterministic_iff (fun w => post (obs w)) target).mp h x y ne
    (congrArg post same)

/-- For a two-world class with a common old record, exactly one
    separating Boolean answer is necessary and sufficient if available. -/
theorem one_bit (target : Bool → Nat) (ne : target false ≠ target true)
    (test : Bool → Bool) :
    (∃ f : Bool → Nat, ∀ w, f (test w) = target w) ↔ test false ≠ test true := by
  rw [deterministic_iff]
  constructor
  · exact fun h => h false true ne
  · intro sep x y h
    cases x <;> cases y
    · exact (h rfl).elim
    · exact sep
    · exact Ne.symm sep
    · exact (h rfl).elim

/-- With an answer in each world, even one bit of nondeterminism on
    either side destroys exact Boolean separation. -/
theorem binary_support (p : Bool → Bool → Prop) (target : Bool → Nat)
    (ne : target false ≠ target true) (total : ∀ w, ∃ b, p w b) :
    Identifies p target ↔ ∃ b, (∀ u, p false u ↔ u = b) ∧
                               (∀ u, p true u ↔ u = !b) := by
  rw [support_iff]
  constructor
  · intro sep
    obtain ⟨b,hb⟩ := total false
    obtain ⟨c,hc⟩ := total true
    have dif : b ≠ c := fun e => sep false true ne c (e ▸ hb) hc
    have eq : c = !b := by cases b <;> cases c <;> simp_all
    refine ⟨b,?_,?_⟩
    · intro u
      constructor
      · intro hu
        have h : u ≠ c := fun e => sep false true ne c (e ▸ hu) hc
        clear eq sep total; cases b <;> cases c <;> cases u <;> simp_all
      · rintro rfl
        exact hb
    · intro u
      constructor
      · intro hu
        have h : b ≠ u := fun e => sep false true ne u (e ▸ hb) hu
        cases b <;> cases u <;> simp_all
      · rw [← eq]
        rintro rfl
        exact hc
  · rintro ⟨b,h0,h1⟩ x y diff u hx hy
    cases x <;> cases y <;> cases u <;> cases b <;> simp_all

/-- A fixed panel must hit each conflicting pair that the old record misses.
    The whole set of answers is encoded as the values of selected probes. -/
theorem fixed_iff {Q : Type} (old : W → R) (ask : Q → W → Bool)
    (chosen : Q → Prop) (target : W → Nat) :
    (∃ f : (R × ({q // chosen q} → Bool)) → Nat,
      ∀ w, f (old w, fun q => ask q.val w) = target w) ↔
    ∀ x y, old x = old y → target x ≠ target y →
      ∃ q, chosen q ∧ ask q x ≠ ask q y := by
  classical
  rw [deterministic_iff (fun w => (old w, fun q : {q // chosen q} => ask q.val w))]
  constructor
  · intro h x y same ne
    apply Classical.byContradiction
    intro miss
    apply h x y ne
    refine Prod.ext same (funext fun q => ?_)
    exact Classical.byContradiction fun d => miss ⟨q.val,q.property,d⟩
  · intro h x y ne eq
    obtain ⟨q,hq,d⟩ := h x y (congrArg Prod.fst eq) ne
    exact d (congrFun (congrArg Prod.snd eq) ⟨q,hq⟩)

/-- The minimum evidence for one positive tier: keep a possible world
    and exclude every world still vetoing that tier, possibly leaving
    several exact ceilings unresolved. -/
theorem tier_iff (ws : List Profile) (cap limit t : Nat) (pos : 0 < t) :
    t ≤ ceiling ws cap limit ↔
    ws ≠ [] ∧ ∀ w ∈ ws, t ≤ ceiling [w] cap limit := by
  have bridge (n : ws ≠ []) :=
    indistinguishable (fun _ => ()) (fun _ => t) () ws cap limit n (by simp)
  constructor
  · intro h
    have n : ws ≠ [] := by
      rintro rfl
      simp [ceiling] at h
      omega
    exact ⟨n,fun w hw => (greatest _ _ _ _).mpr ((bridge n).mpr h w hw)⟩
  · rintro ⟨n,h⟩
    exact (bridge n).mp fun w hw => (greatest _ _ _ _).mp (h w hw)

end DiffusionEvidence

namespace DiffusionEvidence
open GovernanceValue

/-- Both marginal answers are completely ambiguous. In one possible
    joint model the answers agree iff the world is false. -/
def linked (w : Bool) (r : Bool × Bool) : Prop := (r.1 != r.2) = w

theorem joint_identifies :
    Identifies linked Bool.toNat ∧
    (∀ w b : Bool, ∃ c, linked w (b,c)) ∧
    (∀ w c : Bool, ∃ b, linked w (b,c)) := by
  refine ⟨⟨fun r => (r.1 != r.2).toNat, ?_⟩,?_,?_⟩
  · intro w r h
    exact congrArg Bool.toNat h
  · unfold linked; decide
  · unfold linked; decide

/-- A different joint model with exactly the same marginal supports
    can make the pair useless. -/
theorem full_overlap :
    ¬ Identifies (fun (_ : Bool) (_ : Bool × Bool) => True) Bool.toNat := by
  intro h
  exact (support_iff _ _).mp h false true (by decide) (false,false) trivial trivial

/-- A uniquely favorable answer can certify a tier on one branch even
    if the other answer is ambiguous. -/
def asymmetric (w answer : Bool) : Prop := answer = true → w = true

theorem one_sided :
    (∀ w, asymmetric w true → w = true) ∧
    ¬ Identifies asymmetric Bool.toNat := by
  refine ⟨fun _ h => h rfl, ?_⟩
  intro h
  exact (support_iff _ _).mp h false true (by decide) false (by simp [asymmetric]) (by simp [asymmetric])

/-- Effective ceilings, including the external cap. A policy change
    can erase the need for further evidence. -/
theorem authority_collapse :
    ceiling [quiet] 3 1 ≠ ceiling [uncertain] 3 1 ∧
    ceiling [quiet] 1 1 = ceiling [uncertain] 1 1 := by decide

end DiffusionEvidence

#print axioms DiffusionEvidence.support_iff
#print axioms DiffusionEvidence.deterministic_iff
#print axioms DiffusionEvidence.no_postprocessing
#print axioms DiffusionEvidence.one_bit
#print axioms DiffusionEvidence.binary_support
#print axioms DiffusionEvidence.fixed_iff
#print axioms DiffusionEvidence.tier_iff
#print axioms DiffusionEvidence.joint_identifies
#print axioms DiffusionEvidence.full_overlap
#print axioms DiffusionEvidence.one_sided
#print axioms DiffusionEvidence.authority_collapse
