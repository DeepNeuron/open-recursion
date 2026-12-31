import Std
namespace Discovery
variable {World Probe : Type}

/-- The next exposure may depend on the last reading. -/
inductive Plan (P : Type) where
  | stop (verdict : Bool)
  | ask (p : P) (dark bright : Plan P)

def run (read : World → Probe → Bool) (w : World) : Plan Probe → Bool
  | .stop b => b
  | .ask p dark bright =>
    if read w p then run read w bright else run read w dark

def Allowed (ok : Probe → Prop) : Plan Probe → Prop
  | .stop _ => True
  | .ask p l r => ok p ∧ Allowed ok l ∧ Allowed ok r

-- Even an adaptive schedule cannot split worlds with identical legal responses.
theorem sameTranscript (read : World → Probe → Bool) (u v : World)
    (ok : Probe → Prop) (same : ∀ p, ok p → read u p = read v p)
    (t : Plan Probe) (h : Allowed ok t) : run read u t = run read v t := by
  induction t with
  | stop => rfl
  | ask p l r il ir =>
    change ok p ∧ Allowed ok l ∧ Allowed ok r at h
    simp only [run, same p h.1, il h.2.1, ir h.2.2]

theorem cannotSeparate (read : World → Probe → Bool) (target : World → Bool)
    (u v : World) (ok : Probe → Prop)
    (same : ∀ p, ok p → read u p = read v p) (different : target u ≠ target v)
    (t : Plan Probe) (h : Allowed ok t) :
    ¬ (run read u t = target u ∧ run read v t = target v) := by
  intro both
  exact different (both.1.symm.trans ((sameTranscript read u v ok same t h).trans both.2))

-- Uniform verdicts at reachable leaves suffice under an honest response model.
def Cert (read : World → Probe → Bool) (target : World → Bool)
    (possible : World → Prop) : Plan Probe → Prop
  | .stop b => ∀ w, possible w → b = target w
  | .ask p l r =>
    Cert read target (fun w => possible w ∧ read w p = false) l ∧
    Cert read target (fun w => possible w ∧ read w p = true) r

theorem certified (read : World → Probe → Bool) (target : World → Bool)
    (t : Plan Probe) (possible : World → Prop) (h : Cert read target possible t)
    (w : World) (hw : possible w) : run read w t = target w := by
  induction t generalizing possible with
  | stop b =>
    simp only [Cert] at h
    exact h w hw
  | ask p l r il ir =>
    simp only [Cert] at h
    cases hp : read w p with
    | false => simpa [run, hp] using il _ h.1 ⟨hw, hp⟩
    | true => simpa [run, hp] using ir _ h.2 ⟨hw, hp⟩

-- Panel 25. Bit 0 is the optical gate. Duplicate signatures are harmless.
def optical := [21,37,51,53]
def bypass := [30,46,52,58]
def flash (w p : Nat) : Bool := (w &&& p) == w
def legal := (List.range 64).filter fun p =>
  p != 0 && ((List.range 6).filter (fun j => p.testBit j)).length ≤ 4
def witness : Plan Nat :=
  .ask 53 (.ask 51 (.stop false) (.stop true)) (.ask 52 (.stop true) (.stop false))

theorem works :
    Allowed (fun p => p ∈ legal) witness ∧
    optical.all (fun w => run flash w witness) = true ∧
    bypass.all (fun w => !(run flash w witness)) = true := by
  simp only [witness, Allowed]
  decide +kernel

def collision (p q : Nat) : Bool :=
  optical.any fun a => bypass.any fun b =>
    (flash a p == flash b p) && (flash a q == flash b q)

/-- All 56² ordered fixed pairs, including repetitions. -/
theorem fixedPairs : legal.length = 56 ∧
    (legal.all fun p => legal.all fun q => collision p q) = true := by
  set_option maxRecDepth 10000 in
    set_option maxHeartbeats 4000000 in
      decide +kernel

theorem noFixedDecoder (p q : Nat) (hp : p ∈ legal) (hq : q ∈ legal)
    (f : Bool → Bool → Bool) :
    ¬ ((∀ a ∈ optical, f (flash a p) (flash a q) = true) ∧
       (∀ b ∈ bypass, f (flash b p) (flash b q) = false)) := by
  have c := List.all_eq_true.mp (List.all_eq_true.mp fixedPairs.2 p hp) q hq
  simp only [collision, List.any_eq_true, Bool.and_eq_true, beq_iff_eq] at c
  obtain ⟨a, ha, b, hb, e, g⟩ := c
  intro both
  have h := both.1 a ha
  rw [e, g, both.2 b hb] at h
  contradiction

#print axioms certified
#print axioms cannotSeparate
#print axioms works
#print axioms noFixedDecoder
end Discovery
