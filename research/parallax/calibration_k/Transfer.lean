import Calibration
import Bounds
import Sampling

/- Link the fixed-panel counts directly to PARALLAX IV. -/
namespace Transfer
open EvaluatorAudit Calibration FixedDraw

def flags : Panel → Panel → List Bool
  | a :: xs, b :: ys => (a.1 != b.1) :: (a.2 != b.2) :: flags xs ys
  | _, _ => []

theorem aligned (xs ys : Panel) (len : ys.length = xs.length) :
    (flags xs ys).length = 2 * xs.length ∧ hits (flags xs ys) = distance xs ys := by
  induction xs generalizing ys with
  | nil => simp [flags, hits, distance]
  | cons x xs ih =>
    cases ys with
    | nil => simp at len
    | cons y ys =>
      obtain ⟨l,e⟩ := ih ys (by simpa using len)
      simp [flags, hits, distance, edits, differs, e, l]
      omega

theorem deterministic (xs ys : Panel) (len : ys.length = xs.length)
    (reports : List Bool) (u c : Nat)
    (consistent : Possible reports u c (hits (flags xs ys))) :
    Window xs (u + min reports.length (hits reports + c)) (discord ys) := by
  apply (EvaluatorAudit.sharp ..).mp
  exact ⟨ys,len,by rw [← (aligned xs ys len).2]; exact ((Calibration.sharp ..).mp consistent).2,rfl⟩

/-- For a fixed pair of panels, a random upper limit gives at least the same
    coverage to the discrepancy window. No independence of the two summaries
    is required. The true sampling law must still be specified correctly. -/
theorem confidence {A : Type} (xs ys : Panel) (len : ys.length = xs.length)
    (draws : List A) (score : Nat → A → Nat) (p q : Nat) (x : A → Nat)
    (valid : ∀ a ∈ draws, score (distance xs ys) a ≤ x a) :
    q * draws.countP (fun a => decide
      (¬ Window xs (upper draws score (2 * xs.length) p q (x a)) (discord ys)))
      ≤ p * draws.length := by
  have hk : distance xs ys ≤ 2 * xs.length := by
    rw [← (aligned xs ys len).2, ← (aligned xs ys len).1]
    exact total_le _
  apply rank_bound draws (score (distance xs ys))
  intro a mem fail
  have outside := of_decide_eq_true fail
  apply Nat.le_trans (Nat.mul_le_mul_left q (show
    tail draws (score (distance xs ys)) (score (distance xs ys) a) ≤
    tail draws (score (distance xs ys)) (x a) from
    tail_mono draws _ _ _ (valid a mem)))
  apply Nat.le_of_not_gt
  intro big
  apply outside
  apply (EvaluatorAudit.sharp ..).mp
  exact ⟨ys, len, retained_le _ _ _ hk (decide_eq_true big), rfl⟩

end Transfer
#print axioms Transfer.aligned
#print axioms Transfer.deterministic
#print axioms Transfer.confidence
