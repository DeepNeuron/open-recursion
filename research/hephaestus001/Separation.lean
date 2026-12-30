import Std

/- The lower bound follows a single real A word through any decision tree.
   The upper bound decodes every A and B word. Bits 0..6 are sites 1..7. -/
namespace Hephaestus
set_option maxRecDepth 8192
set_option maxHeartbeats 4000000

def bits : List Nat := [1,2,4,8,16,32,64]
def masks := List.range 128
def lines : List Nat := [7,25,97,42,82,76,52]
def words := (List.range 8).map fun j =>
  ((j % 2)*85) ^^^ (((j/2)%2)*102) ^^^ ((j/4)*120)
def double := bits.flatMap fun i => (bits.filter (i < ·)).map (i ||| ·)
def observations (errors : List Nat) :=
  words.flatMap fun u => errors.map fun x => u ^^^ x

def b (y i : Nat) := y / i % 2
def syn (y : Nat) := b y 1 ^^^ (2*b y 2) ^^^ (3*b y 4) ^^^
  (4*b y 8) ^^^ (5*b y 16) ^^^ (6*b y 32) ^^^ (7*b y 64)
def price (m : Nat) := 2*b m 1 + 3*b m 2 + 6*b m 4 + 2*b m 8 +
  5*b m 16 + 4*b m 32 + 3*b m 64
def cut (m q : Nat) := m ^^^ (m &&& q)
def hasLine (m : Nat) := lines.any fun l => (l &&& m) == l
def survives (m : Nat) := hasLine m && bits.all fun q => hasLine (cut m q)

-- The syndrome correction is one-hot. The decoder needs only the line's
-- three returned bits, plus the independently supplied syndrome.
def parity (m : Nat) := (bits.map fun i => b m i).sum % 2
def decode (l y : Nat) :=
  (parity (l &&& y) + b l (2 ^ (syn y - 1))) % 2

theorem decoder :
    ∀ l ∈ lines, (∀ y ∈ observations bits, syn y ≠ 0 ∧ decode l y = 0) ∧
                 (∀ y ∈ observations double, syn y ≠ 0 ∧ decode l y = 1) := by decide

-- For each line there is a real B word agreeing with A word 1 off it.
theorem rivals : 1 ∈ observations bits ∧
    ∀ l ∈ lines, (1 ^^^ l) ∈ observations double ∧ syn (1 ^^^ l) = syn 1 := by decide

def distinguishes (m : Nat) : Bool :=
  lines.all fun l => (1 &&& m) != ((1 ^^^ l) &&& m)

theorem necessity : ∀ m ∈ masks, distinguishes m = hasLine m := by decide

theorem fixed :
    (masks.filter fun m => hasLine m && price m ≤ 9) = [25,42,97] ∧
    (∀ m ∈ masks, hasLine m = true → 9 ≤ price m) ∧
    (masks.filter fun m => survives m && price m ≤ 19) = [123] ∧
    (∀ m ∈ masks, survives m = true → 19 ≤ price m) := by decide

-- A collision on sites 1,2,4,6,7 after losing 6.
theorem trap :
    32 ∈ observations bits ∧ 20 ∈ observations double ∧ syn 32 = syn 20 ∧
    (32 &&& cut 107 32) = (20 &&& cut 107 32) := by decide

-- Follow the transcript of A word 1, keeping both success and loss.
-- lost=0 means no loss yet. Every attempted channel is charged once.
inductive Trace : Nat → Nat → Nat → Prop
  | done {m lost budget} (ok : distinguishes m = true) : Trace m lost budget
  | ask {m lost budget q} (legal : q ∈ bits) (fresh : (m ||| lost) &&& q = 0)
      (paid : price q ≤ budget)
      (reply : Trace (m ||| q) lost (budget - price q))
      (miss : lost = 0 → Trace m q (budget - price q)) :
      Trace m lost budget

-- After losing the query which would first complete a line, two lines
-- are required in the paid union. One uses that query, one avoids it.
def completes (m q : Nat) :=
  lines.any fun l => (l &&& q) != 0 && (l &&& (m ||| q)) == l

def goodEdge (m q : Nat) : Prop :=
    (m ||| q) ∈ masks ∧ price (m ||| q) ≤ price m + price q ∧
    (hasLine m = false → hasLine (m ||| q) = true → completes m q = true) ∧
    (m &&& q = 0 → hasLine m = true → completes m q = true → 14 ≤ price m + price q)

instance (m q : Nat) : Decidable (goodEdge m q) := by unfold goodEdge; infer_instance

private theorem edge1 : ∀ m ∈ masks, goodEdge m 1 := by decide +kernel
private theorem edge2 : ∀ m ∈ masks, goodEdge m 2 := by decide +kernel
private theorem edge4 : ∀ m ∈ masks, goodEdge m 4 := by decide +kernel
private theorem edge8 : ∀ m ∈ masks, goodEdge m 8 := by decide +kernel
private theorem edge16 : ∀ m ∈ masks, goodEdge m 16 := by decide +kernel
private theorem edge32 : ∀ m ∈ masks, goodEdge m 32 := by decide +kernel
private theorem edge64 : ∀ m ∈ masks, goodEdge m 64 := by decide +kernel

theorem geometry : ∀ m ∈ masks, ∀ q ∈ bits, goodEdge m q := by
  intro m hm q hq
  simp only [bits, List.mem_cons, List.not_mem_nil, or_false] at hq
  rcases hq with rfl | rfl | rfl | rfl | rfl | rfl | rfl
  · exact edge1 m hm
  · exact edge2 m hm
  · exact edge4 m hm
  · exact edge8 m hm
  · exact edge16 m hm
  · exact edge32 m hm
  · exact edge64 m hm

private theorem absorb (x y : Nat) : x ||| (x &&& y) = x := by
  apply Nat.eq_of_testBit_eq
  intro i
  simp [Nat.testBit_or, Nat.testBit_and]
  exact fun h _ => h

private theorem fresh_after (m q lost : Nat) (hf : m &&& lost = 0) (fresh : (m ||| lost) &&& q = 0) :
    (m ||| q) &&& lost = 0 := by
  apply Nat.eq_of_testBit_eq
  intro i
  have a := congrArg (fun n : Nat => n.testBit i) hf
  have b := congrArg (fun n : Nat => n.testBit i) fresh
  simp only [Nat.testBit_or, Nat.testBit_and, Nat.zero_testBit] at a b ⊢
  cases h : m.testBit i <;> cases k : q.testBit i <;> cases l : lost.testBit i <;> simp [h,k,l] at a b ⊢

theorem extendLine {m q : Nat} (h : completes m q = true) (r : Nat) :
    completes (m ||| r) q = true := by
  simp only [completes, List.any_eq_true, Bool.and_eq_true, beq_iff_eq] at h ⊢
  obtain ⟨l, hl, hq, he⟩ := h
  refine ⟨l, hl, hq, ?_⟩
  rw [Nat.or_assoc, Nat.or_comm r q, ← Nat.or_assoc, Nat.and_or_distrib_left, he]
  exact absorb _ _

theorem lower {m lost budget : Nat} (t : Trace m lost budget) (hm : m ∈ masks) :
    (lost = 0 → hasLine m = false → 14 ≤ price m + budget) ∧
    (lost ∈ bits → m &&& lost = 0 → completes m lost = true →
        14 ≤ price m + price lost + budget) := by
  induction t with
  | @done m lost budget ok =>
    rw [necessity _ hm] at ok
    constructor
    · intro _ h; simp [ok] at h
    · intro hq hf hc
      have rule := geometry m hm lost hq
      unfold goodEdge at rule
      have := rule.2.2.2 hf ok hc
      omega
  | @ask m lost budget q legal fresh paid _ _ ih il =>
    have rule := geometry m hm q legal
    unfold goodEdge at rule
    obtain ⟨hmask, cost, close, _⟩ := rule
    have next := ih hmask
    constructor
    · intro hz blind
      cases h : hasLine (m ||| q) with
      | false =>
        have := next.1 hz h
        omega
      | true =>
        rw [hz, Nat.or_zero] at fresh
        have := (il hz hm).2 legal fresh (close blind h)
        omega
    · intro hq hf hc
      have clean : (m ||| q) &&& lost = 0 := fresh_after m q lost hf fresh
      have := next.2 hq clean (extendLine hc q)
      omega

theorem feedback_min {budget : Nat} (t : Trace 0 0 budget) : 14 ≤ budget := by
  have h := (lower t (by decide)).1 rfl (by decide)
  rw [show price 0 = 0 by decide, Nat.zero_add] at h
  exact h

-- Each path lists successful attempts followed by an optional charged
-- erasure in the given order, then the successful fallback attempts.
def paths : List (List Nat × Nat × List Nat) :=
  [([1,32,64],0,[]), ([],1,[2,8,32]), ([1],32,[8,16]), ([1,32],64,[2,8])]
def summary (p : List Nat × Nat × List Nat) :=
  let successes := p.1 ++ p.2.2
  let attempted := p.1 ++ [p.2.1] ++ p.2.2
  (hasLine (successes.foldl (· ||| ·) 0), (attempted.map price).sum)

theorem feedback_paths :
    paths.map summary = [(true,9),(true,11),(true,13),(true,14)] := by decide

-- Semantics of a decision tree at one supplied syndrome. The returned
-- bit values r are allowed to influence every future choice.
def pureCell (s m r : Nat) : Prop :=
  ∀ x ∈ observations bits, ∀ y ∈ observations double,
    syn x = s → syn y = s → x &&& m = r → y &&& m = r → False

inductive Solves : Nat → Nat → Nat → Nat → Nat → Prop
  | stop {s m r lost budget} (known : pureCell s m r) : Solves s m r lost budget
  | read {s m r lost budget q} (legal : q ∈ bits) (fresh : (m ||| lost) &&& q = 0)
      (paid : price q ≤ budget)
      (reply : ∀ v : Nat, Solves s (m ||| q) (r ||| (v &&& q)) lost (budget - price q))
      (miss : lost = 0 → Solves s m r q (budget - price q)) :
      Solves s m r lost budget

theorem trace_of_tree {s m r lost budget : Nat} (t : Solves s m r lost budget)
    (hs : s = syn 1) (hr : r = 1 &&& m) : Trace m lost budget := by
  induction t with
  | stop known =>
    apply Trace.done
    simp only [distinguishes, List.all_eq_true, bne_iff_ne]
    intro l hl he
    obtain ⟨hy, hsy⟩ := rivals.2 l hl
    exact known 1 rivals.1 _ hy hs.symm (hsy.trans hs.symm) hr.symm (he.symm.trans hr.symm)
  | read legal fresh paid _ _ ih il =>
    apply Trace.ask legal fresh paid
    · exact ih 1 (by rw [hr, Nat.and_or_distrib_left])
    · exact fun h => il h hr

theorem optimal_lower {budget : Nat} (t : ∀ s, Solves s 0 0 0 budget) : 14 ≤ budget :=
  feedback_min (trace_of_tree (t (syn 1)) rfl (by decide))

private theorem restrict_eq {m l x y : Nat} (sub : l &&& m = l) (eq : x &&& m = y &&& m) :
    l &&& x = l &&& y := by
  have h := congrArg (fun n => l &&& n) eq
  dsimp at h
  rw [Nat.and_comm x m, Nat.and_comm y m, ← Nat.and_assoc, ← Nat.and_assoc, sub] at h
  exact h

theorem finish {s m r lost budget : Nat} (h : hasLine m = true) : Solves s m r lost budget := by
  apply Solves.stop
  simp only [hasLine, List.any_eq_true, beq_iff_eq] at h
  obtain ⟨l, hl, sub⟩ := h
  intro x hx y hy sx sy ex ey
  have a := ((decoder l hl).1 x hx).2
  have b' := ((decoder l hl).2 y hy).2
  unfold decode at a b'
  rw [restrict_eq sub (ex.trans ey.symm), sx, ← sy] at a
  omega

-- Probe 1,6,7. Repair with 246,145,246 on the respective loss branches.
theorem optimal_upper (s : Nat) : Solves s 0 0 0 14 := by
  apply Solves.read (q := 1) (by decide) (by decide) (by decide)
  · intro _
    apply Solves.read (q := 32) (by decide) (by decide) (by decide)
    · intro _
      apply Solves.read (q := 64) (by decide) (by decide) (by decide)
      · intro _; exact finish (by decide)
      · intro _
        apply Solves.read (q := 2) (by decide) (by decide) (by decide)
        · intro _
          apply Solves.read (q := 8) (by decide) (by decide) (by decide)
          · intro _; exact finish (by decide)
          · intro h; contradiction
        · intro h; contradiction
    · intro _
      apply Solves.read (q := 8) (by decide) (by decide) (by decide)
      · intro _
        apply Solves.read (q := 16) (by decide) (by decide) (by decide)
        · intro _; exact finish (by decide)
        · intro h; contradiction
      · intro h; contradiction
  · intro _
    apply Solves.read (q := 2) (by decide) (by decide) (by decide)
    · intro _
      apply Solves.read (q := 8) (by decide) (by decide) (by decide)
      · intro _
        apply Solves.read (q := 32) (by decide) (by decide) (by decide)
        · intro _; exact finish (by decide)
        · intro h; contradiction
      · intro h; contradiction
    · intro h; contradiction

#print axioms optimal_lower
#print axioms optimal_upper

#print axioms decoder
#print axioms rivals
#print axioms necessity
#print axioms fixed
#print axioms trap
#print axioms geometry
#print axioms lower
#print axioms feedback_min
#print axioms feedback_paths
end Hephaestus
