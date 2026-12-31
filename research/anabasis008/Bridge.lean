import Dynamics
import Humility

namespace Escape
open Cmd

-- Read the next move after i repetitions of the same command.
def unary (v : Sensor) (cmd : Cmd) : Humility.Trace :=
  fun i => move (after (decode v) (List.replicate i cmd)) cmd

theorem unaryA (z : Stock) : unary (encode z) a = Humility.cap z.1 := by
  funext i
  rcases z with ⟨x,y⟩
  simp [unary, invert, useA, move, advance, Humility.cap]
  by_cases hi : i < x <;> simp [hi] <;> omega

theorem unaryC (z : Stock) : unary (encode z) c = Humility.cap z.2 := by
  funext i
  rcases z with ⟨x,y⟩
  simp [unary, invert, useC, move, advance, Humility.cap]
  by_cases hi : i < y <;> simp [hi] <;> omega

-- The new representation forecasts both horizons. Some members of the class
-- from 007 fit each five-move prefix. None can fit either future.
theorem escape (z : Stock) (hx : 5 ≤ z.1) (hy : 5 ≤ z.2) :
    Humility.moves 5 (unary (encode z) a) ∧
    Humility.moves 5 (unary (encode z) c) ∧
    ¬Humility.realizes 5 (unary (encode z) a) ∧
    ¬Humility.realizes 5 (unary (encode z) c) := by
  rw [unaryA, unaryC, Humility.exactBudget, Humility.exactBudget]
  exact ⟨fun i hi => (Humility.capStop z.1).1 i (by omega),
    fun i hi => (Humility.capStop z.2).1 i (by omega), by omega, by omega⟩

end Escape
