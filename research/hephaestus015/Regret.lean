import Std

namespace Regret

variable {W A : Type}

/-- A cell has one representative and a list of other possible worlds.
Each cell permits one action. Units are integer ticks of a bounded payoff. -/
structure Cell (W : Type) where
  rep : W
  rest : List W
  unique : (rep :: rest).Nodup

def score (u : W → A → Nat) (a : A) (ws : List W) : Nat :=
  (ws.map (fun w => u w a)).sum

def full (u : W → A → Nat) (f : W → A) (ws : List W) : Nat :=
  (ws.map (fun w => u w (f w))).sum

private theorem bounded (u : W → A → Nat) (f : W → A) (ws : List W)
    (b : Nat) (cap : ∀ w a, u w a ≤ b) : full u f ws ≤ ws.length * b := by
  induction ws with
  | nil => simp [full]
  | cons w ws ih =>
    have hw := cap w (f w)
    simp only [full, List.map_cons, List.sum_cons, List.length_cons, Nat.succ_mul] at *
    omega

/-- A decoder can imitate any full-information policy at the representative.
There is at most one unit of regret for each other world. -/
theorem upper (u : W → A → Nat) (f : W → A) (b : Nat)
    (cap : ∀ w a, u w a ≤ b) (c : Cell W) :
    full u f (c.rep :: c.rest) ≤
      score u (f c.rep) (c.rep :: c.rest) + c.rest.length * b := by
  have h := bounded u f c.rest b cap
  simp only [full, score, List.map_cons, List.sum_cons] at *
  omega

variable [DecidableEq W]

def guess (b : Nat) (w a : W) : Nat := if w = a then b else 0

private theorem miss (b : Nat) (a : W) (ws : List W) (absent : a ∉ ws) :
    score (guess b) a ws = 0 := by
  induction ws with
  | nil => rfl
  | cons w ws ih =>
    simp only [List.mem_cons, not_or] at absent
    have rest := ih absent.2
    simp [score, guess, Ne.symm absent.1] at rest ⊢
    exact rest

private theorem once (b : Nat) (a : W) (ws : List W) (nd : ws.Nodup) :
    score (guess b) a ws ≤ b := by
  induction ws with
  | nil => simp [score]
  | cons w ws ih =>
    obtain ⟨h, t⟩ := List.nodup_cons.mp nd
    change guess b w a + score (guess b) a ws ≤ b
    by_cases eq : w = a
    · subst w; simp [miss b a ws h, guess]
    · simpa [guess, eq] using ih t

private theorem perfect (b : Nat) (ws : List W) :
    full (guess b) id ws = ws.length * b := by
  induction ws with
  | nil => simp [full]
  | cons w ws ih =>
    simp only [full, List.map_cons, List.sum_cons, List.length_cons, Nat.succ_mul,
      guess, id_eq, if_true] at *
    omega

/-- Guessing the world attains the upper regret bound in every cell at once. -/
theorem tight (b : Nat) (a : W) (c : Cell W) :
    score (guess b) a (c.rep :: c.rest) + c.rest.length * b ≤
      full (guess b) id (c.rep :: c.rest) := by
  rw [perfect, List.length_cons, Nat.succ_mul]
  have h := once b a _ c.unique
  omega

/-- Raw has four cells at worst, a robust replacement has eight.
Multiply both average losses by eight. The fee is paid once per trial. -/
theorem price (b fee : Nat) :
    (8 * fee < 4 * b ↔ 2 * fee < b) ∧
    (8 * fee = 4 * b ↔ 2 * fee = b) ∧
    (8 * fee > 4 * b ↔ 2 * fee > b) := by omega

theorem constant_task (base fee : Int) (positive : 0 < fee) :
    base - fee < base := by omega


/-- Summing over a partition counts one representative per cell.
The indexing by cell lets the later decision maker choose freely in each. -/
def total (cs : List (Cell W)) (value : Cell W → Nat) : Nat :=
  (cs.map value).sum

def population (cs : List (Cell W)) : Nat :=
  total cs (fun c => c.rest.length + 1)

omit [DecidableEq W] in
private theorem combine (cs : List (Cell W)) (p q : Cell W → Nat) (b : Nat)
    (le : ∀ c, p c ≤ q c + c.rest.length * b) :
    total cs p + cs.length * b ≤ total cs q + population cs * b := by
  induction cs with
  | nil => simp [population, total]
  | cons c cs ih =>
    have hc := le c
    simp only [population, total, List.map_cons, List.sum_cons, List.length_cons,
      Nat.add_mul, Nat.one_mul] at *
    omega

omit [DecidableEq W] in
theorem total_upper (cs : List (Cell W)) (u : W → A → Nat)
    (f : W → A) (b : Nat) (cap : ∀ w a, u w a ≤ b) :
    ∃ d : Cell W → A,
      total cs (fun c => full u f (c.rep :: c.rest)) + cs.length * b ≤
      total cs (fun c => score u (d c) (c.rep :: c.rest)) + population cs * b := by
  exact ⟨fun c => f c.rep, combine cs _ _ b (upper u f b cap)⟩

theorem total_tight (cs : List (Cell W)) (b : Nat) (d : Cell W → W) :
    total cs (fun c => score (guess b) (d c) (c.rep :: c.rest)) + population cs * b ≤
    total cs (fun c => full (guess b) id (c.rep :: c.rest)) + cs.length * b := by
  induction cs with
  | nil => simp [population, total]
  | cons c cs ih =>
    have hc := tight b (d c) c
    simp only [population, total, List.map_cons, List.sum_cons, List.length_cons,
      Nat.add_mul, Nat.one_mul] at *
    omega

#print axioms upper
#print axioms tight
#print axioms total_upper
#print axioms total_tight
#print axioms price
#print axioms constant_task
end Regret
