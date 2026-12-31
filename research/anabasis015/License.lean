import Composition
namespace Forgetting

variable {I W : Type}

-- Exact preservation of which hypotheses survive. Compatible worlds
-- encode what the audit has not ruled out.
def safe (full kept : List (Signal I)) (target : Word I) (L : Word I → Prop) :=
  ∀ f, L f → (fits kept target f ↔ fits full target f)

def licensed (possible : W → Prop) (future : W → Word I → Prop)
    (full kept : List (Signal I)) (target : Word I) :=
  ∀ w, possible w → safe full kept target (future w)

theorem criterion (possible : W → Prop) (future : W → Word I → Prop)
    (full kept : List (Signal I)) (target : Word I) (sub : ∀ x ∈ kept, x ∈ full) :
    licensed possible future full kept target ↔
    ¬ ∃ w f, possible w ∧ future w f ∧ fits kept target f ∧ ¬ fits full target f := by
  constructor
  · rintro ok ⟨w,f,p,h,keptFit,bad⟩
    exact bad ((ok w p f h).mp keptFit)
  · intro none w p f h
    exact ⟨fun k => Classical.byContradiction (fun bad => none ⟨w,f,p,h,k,bad⟩),
           fun a x hx => a x (sub x hx)⟩

-- Only the upper bound has to persist. Future withdrawal of rules
-- cannot invalidate an approval made for the full language.
theorem shrink {A K : List (Signal I)} {target : Word I} {L M : Word I → Prop}
    (ok : safe A K target L) (sub : ∀ f, M f → L f) : safe A K target M :=
  fun f h => ok f (sub f h)

theorem noLicense (possible : W → Prop) (future : W → Word I → Prop)
    (full kept : List (Signal I)) (target : Word I)
    (live : ∀ x ∈ full, ∃ i, x i = true) (sub : ∀ x ∈ kept, x ∈ full)
    (missing : ∃ x ∈ full, x ∉ kept)
    (drift : ∃ w, possible w ∧ ∀ f, Generated f → future w f) :
    ¬ licensed possible future full kept target := by
  obtain ⟨w,p,admit⟩ := drift
  obtain ⟨f,g,ok,bad⟩ := expansionBreaks full kept target live sub missing
  exact fun yes => bad ((yes w p f (admit f g)).mp ok)

abbrev Op := Bool → Bool → Bool

def increases (f : Word I) :=
  ∀ x y, (∀ i, x i = true → y i = true) → f x = true → f y = true

inductive Terms (a b : Op) : Word I → Prop
  | reset : Terms a b (fun _ => false)
  | slot (i : I) : Terms a b (fun x => x i)
  | first {f g} : Terms a b f → Terms a b g → Terms a b (fun x => a (f x) (g x))
  | second {f g} : Terms a b f → Terms a b g → Terms a b (fun x => b (f x) (g x))

theorem liftMono (op : Op) (zero : op false false = false)
    (joint : op true true = true) {f g : Word I} (hf : increases f) (hg : increases g) :
    increases (fun x => op (f x) (g x)) := by
  intro x y h
  have a := hf x y h
  have b := hg x y h
  cases u : f x <;> cases v : g x <;> cases s : f y <;> cases t : g y <;>
    simp [u,v,s,t,zero,joint] at *

theorem twoAnswers (a b : Op) (az : a false false = false) (bz : b false false = false)
    (aa : a true true = true) (bb : b true true = true)
    {f : Word I} (h : Terms a b f) : increases f := by
  induction h with
  | reset => exact fun _ _ _ x => x
  | slot i => exact fun _ _ le => le i
  | first _ _ u v => exact liftMono a az aa u v
  | second _ _ u v => exact liftMono b bz bb u v

theorem shortCertificate (a b : Op) (az : a false false = false) (bz : b false false = false)
    (aa : a true true = true) (bb : b true true = true)
    {A K : List (Signal I)} {target : Word I} (h : safe A K target increases) :
    safe A K target (Terms a b) :=
  shrink h (fun _ term => twoAnswers a b az bz aa bb term)

-- AND with XOR is also expressive enough. A single queried operation
-- can always be completed as one of OR, AND or XOR, with a suitable partner.
theorem universal (a b : Op)
    (rich : (a = Bool.or ∧ b = Bool.xor) ∨ (a = Bool.and ∧ b = Bool.xor) ∨
            (a = Bool.xor ∧ b = Bool.or)) {f : Word I}
    (g : Generated f) : Terms a b f := by
  induction g with
  | silent => exact .reset
  | slot i => exact .slot i
  | parity _ _ p q =>
    rcases rich with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
    · exact .second p q
    · exact .second p q
    · exact .first p q
  | @union f g _ _ p q =>
    rcases rich with ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩
    · exact .first p q
    · have eq : (fun x => f x || g x) =
          (fun x => Bool.xor (Bool.xor (f x) (g x)) (f x && g x)) := by
        funext x
        cases f x <;> cases g x <;> rfl
      rw [eq]
      exact .second (.second p q) (.first p q)
    · exact .second p q

-- By symmetry call the audited operation a.
theorem oneAnswer (x y r : Bool) (allowed : x = true ∨ y = true) :
    ∃ a b : Op, a false false = false ∧ b false false = false ∧ a x y = r ∧
      ∀ f : Word I, Generated f → Terms a b f := by
  by_cases on : r = true
  · refine ⟨Bool.or,Bool.xor,rfl,rfl,?_,fun _ => universal _ _ (.inl ⟨rfl,rfl⟩)⟩
    rcases allowed with h | h <;> simp [h,on]
  · by_cases joint : x && y
    · refine ⟨Bool.xor,Bool.or,rfl,rfl,?_,fun _ => universal _ _ (.inr (.inr ⟨rfl,rfl⟩))⟩
      simp at joint
      simp [joint.1,joint.2,on]
    · exact ⟨Bool.and,Bool.xor,rfl,rfl,by simp_all,
             fun _ => universal _ _ (.inr (.inl ⟨rfl,rfl⟩))⟩

end Forgetting
