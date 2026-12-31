import Std
namespace Feedback

-- A stream pairs each desired low-to-high bit with any prediction made
-- along this execution. The clean replay can take a different path.
structure Cell where
  want : Bool
  guess : Bool
  inverted : Bool
  retryGuess : Bool

def count (xs : List Cell) := (xs.filter Cell.inverted).length

def readBits : Bool → List Cell → List Bool
  | _, [] => []
  | ok, x :: xs =>
    let reply := (ok && (x.guess == x.want)) != x.inverted
    let bit := if reply then x.guess else !x.guess
    bit :: readBits (ok && (bit == x.want)) xs

theorem clean (xs : List Cell) (h : count xs = 0) :
    readBits true xs = xs.map Cell.want := by
  induction xs with
  | nil => rfl
  | cons x xs ih =>
    cases x with
    | mk want guess inv retry =>
      cases inv <;> simp [count] at h
      have tail := ih (by simpa [count] using h)
      cases want <;> cases guess <;> simp [readBits, tail]

structure Batch where
  cells : List Cell
  checkFault : Bool

def Batch.faults (b : Batch) := count b.cells + b.checkFault.toNat
def Batch.target (b : Batch) := b.cells.map Cell.want
def Batch.draft (b : Batch) := readBits true b.cells
def Batch.accept (b : Batch) := (b.draft == b.target) != b.checkFault

theorem accept_sound (b : Batch) (limit : b.faults ≤ 1) (ok : b.accept = true) :
    b.draft = b.target := by
  cases e : b.checkFault with
  | false => simpa [Batch.accept, e] using ok
  | true =>
    simp [Batch.faults, e] at limit
    exact clean b.cells (by omega)

theorem rejection_spends_fault (b : Batch) (bad : b.accept = false) : 1 ≤ b.faults := by
  by_cases h : count b.cells = 0
  · have eq : b.draft = b.target := clean _ h
    cases e : b.checkFault <;> simp [Batch.accept, Batch.faults, e, eq] at bad ⊢
  · unfold Batch.faults
    omega

def faults (bs : List Batch) := (bs.map Batch.faults).sum
def truth (bs : List Batch) := bs.flatMap Batch.target
def reread (bs : List Batch) (retryFaults : List Bool) : List Cell :=
  ((bs.flatMap Batch.cells).zip retryFaults).map fun p =>
    ⟨p.1.want, p.1.retryGuess, p.2, false⟩

-- Unexpected or unexecuted replies can be padded with false (no inversion).
-- Reserve one replay flag per original bit and drop flags for accepted blocks.
def deliver : List Batch → List Bool → List Bool
  | [], _ => []
  | b :: bs, retry =>
    if b.accept then b.draft ++ deliver bs (retry.drop b.cells.length)
    else readBits true (reread (b :: bs) retry)

def inversions (xs : List Bool) := (xs.filter id).length

theorem retry_clean (xs : List Cell) (flags : List Bool) (size : flags.length = xs.length)
    (none : inversions flags = 0) :
    let ys := (xs.zip flags).map fun p => Cell.mk p.1.want p.1.retryGuess p.2 false
    count ys = 0 ∧ ys.map Cell.want = xs.map Cell.want := by
  induction xs generalizing flags with
  | nil => simp [count]
  | cons x xs ih =>
    cases flags with
    | nil => simp at size
    | cons f flags =>
      cases f <;> simp [inversions] at none
      have h := ih flags (by simpa using size) (by simpa [inversions] using none)
      simpa [List.zip, count] using h

theorem complete (bs : List Batch) (flags : List Bool)
    (size : flags.length = (bs.flatMap Batch.cells).length)
    (limit : faults bs + inversions flags ≤ 1) :
    deliver bs flags = truth bs := by
  induction bs generalizing flags with
  | nil => rfl
  | cons b bs ih =>
    simp only [faults, List.map_cons, List.sum_cons] at limit
    simp only [deliver]
    split
    next ok =>
      have sub : inversions (flags.drop b.cells.length) ≤ inversions flags := by
        unfold inversions
        exact ((List.drop_sublist b.cells.length flags).filter id).length_le
      have eq := ih (flags.drop b.cells.length)
        (by simp [size]; omega) (by unfold faults; omega)
      rw [accept_sound b (by omega) ok, eq]
      simp [truth]
    next bad =>
      have spent := rejection_spends_fault b (by simpa using bad)
      have h := retry_clean _ flags size (by omega)
      unfold reread
      rw [clean _ h.1]
      exact h.2.trans (by simp [truth, Batch.target, List.map_flatMap]; rfl)

#print axioms accept_sound
#print axioms complete
end Feedback

namespace Feedback
-- The last data reply is inverted, then the check lies about that wrong
-- answer. The first reply of this two-position block is honest.
def spoiled : Batch :=
  ⟨[⟨false, false, false, false⟩, ⟨false, false, true, false⟩], true⟩
theorem two_lies : spoiled.faults = 2 ∧ spoiled.accept = true ∧
    spoiled.draft ≠ spoiled.target := by decide
#print axioms two_lies
end Feedback
