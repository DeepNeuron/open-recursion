import Inheritance

namespace Invisible.Fence

inductive Regime where
  | a | b | c | d
  deriving DecidableEq, Repr

open Regime

def need : Regime → Bool
  | a | b => false
  | c | d => true

def moves : Regime → Regime → Bool
  | a, a | a, b | b, a | b, c | c, a | c, d | d, b | d, c => true
  | _, _ => false

/-- False tests for C. True tests for A. -/
def test (q : Bool) (x : Regime) : Bool := if q then x == a else x == c

def town : Model Regime Bool :=
  ⟨fun x => x = a ∨ x = c, fun x y => moves x y = true, test, need⟩

def bit : Protocol Bool Bool :=
  ⟨false, id, fun m r => if m then !r else r, fun m r => !m && r⟩

def cell (m : Bool) (x : Regime) : Prop :=
  if m then x = a ∨ x = d else x ≠ d

theorem invariant (m : Bool) (x : Regime) (r : Reached town bit m x) : cell m x := by
  induction r with
  | first h => rcases h with rfl | rfl <;> simp [bit, cell]
  | @next m x y _ h ih =>
    cases m <;> cases x <;> cases y <;>
      simp_all [town, moves, bit, test, cell]

theorem renewable : Correct town bit := by
  intro m x hx
  have h := invariant m x hx
  cases m <;> cases x <;> simp_all [town, bit, need, test, cell]

/-- In any correct protocol, even with infinitely many symbols, A
    must sometimes be represented by different inherited messages. -/
theorem overlap {M : Type} (policy : Protocol Bool M) (ok : Correct town policy) :
    ∃ m n, Reached town policy m a ∧ Reached town policy n a ∧ m ≠ n := by
  let s := policy.start
  have ha : Reached town policy s a := .first (.inl rfl)
  have hc : Reached town policy s c := .first (.inr rfl)
  let after := fun x => policy.send s (test (policy.ask s) x)
  have aa : Reached town policy (after a) a := .next ha rfl
  have ca : Reached town policy (after c) a := .next hc rfl
  by_cases ea : after a = s
  · by_cases ec : after c = s
    · have hb : Reached town policy (after a) b := .next ha rfl
      have hd : Reached town policy (after c) d := .next hc rfl
      rw [ea] at hb
      rw [ec] at hd
      have ob := ok _ _ hb
      have od := ok _ _ hd
      cases eq : policy.ask s <;> simp [town, eq, test, need] at ob od <;>
        exact Bool.noConfusion (ob.symm.trans od)
    · exact ⟨_, _, ca, ha, ec⟩
  · exact ⟨_, _, aa, ha, ea⟩

/-- Newest verdict first. This history contains every *correct* past
    verdict, so a failure here does not rely on a predecessor's error. -/
inductive Past : List Bool → Regime → Prop
  | initial {x} : town.initial x → Past [] x
  | next {h x y} : Past h x → moves x y = true → Past (need x :: h) y

theorem paired (k : Nat) :
    ∃ h g, Past h c ∧ Past g d ∧ h.length = g.length ∧ h.take k = g.take k ∧
      k ≤ h.length := by
  induction k with
  | zero =>
    have h : Past [] a := .initial (.inl rfl)
    have g : Past [] c := .initial (.inr rfl)
    have h1 : Past [false] a := .next h rfl
    have h2 : Past [false,false] b := .next h1 rfl
    have g1 : Past [true] d := .next g rfl
    have g2 : Past [true,true] c := .next g1 rfl
    exact ⟨_, _, .next h2 rfl, .next g2 rfl, rfl, rfl, Nat.zero_le _⟩
  | succ k ih =>
    obtain ⟨h,g,hc,gd,len,eq,le⟩ := ih
    exact ⟨_, _, .next gd rfl, .next hc rfl, by simp [len], by simp [need, eq],
      by simp [← len, le]⟩

/-- Even the choice of instrument cannot depend only on the year and a
    fixed window of verdicts. Allow the final decoder the full history. -/
theorem no_window (k : Nat) (ask : Nat → List Bool → Bool)
    (decode : List Bool → Bool → Bool) :
    ¬ ∀ h x, Past h x → decode h (test (ask h.length (h.take k)) x) = need x := by
  intro ok
  obtain ⟨h,g,hc,gd,len,eq,_⟩ := paired k
  have ha := ok _ a (.next hc rfl)
  have hd := ok _ d (.next hc rfl)
  have gb := ok _ b (.next gd rfl)
  have gc := ok _ c (.next gd rfl)
  have same : (true :: h).take k = (true :: g).take k := by
    have full : (true :: h).take (k+1) = (true :: g).take (k+1) := by simp [eq]
    simpa only [List.take_take, Nat.min_eq_left (Nat.le_succ k), Nat.min_eq_right (Nat.le_succ k)] using congrArg (List.take k) full
  simp only [need, List.length_cons, len, same] at ha hd gb gc
  cases e : ask (g.length + 1) ((true :: g).take k)
  · simp only [e] at ha hd
    exact Bool.noConfusion (ha.symm.trans hd)
  · simp only [e] at gb gc
    exact Bool.noConfusion (gb.symm.trans gc)

end Invisible.Fence
