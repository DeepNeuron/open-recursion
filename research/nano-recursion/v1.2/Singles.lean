import Proof
namespace Matched

def units : List (List Nat) :=
  [fun i : Nat => i / 9, fun i => i % 9, fun i => i / 27 * 3 + i % 9 / 3].flatMap
    fun key => (List.range 9).map fun n => cells.filter fun i => key i == n

inductive State where
  | stall | solved | fail | timeout
  deriving BEq, Repr

/- Rebuild the 81 cell and 243 unit-digit obligations every round.
   Collect all forced placements before applying any of them. -/
def roundStep (g : Grid) (hidden : Bool) : Option Grid := Id.run do
  let mut next := g
  let opts := (cells.map fun i => if readAt g i == 0 then options g i else []).toArray
  for i in cells do
    if readAt g i == 0 then
      match opts[i]! with
      | [] => return none
      | [d] => next := next.setIfInBounds i d
      | _ => pure ()
  for u in units do
    for d in digits do
      match u.filter (fun i => readAt g i == d) with
      | [] =>
        match u.filter (fun i => opts[i]!.contains d) with
        | [] => return none
        | [i] =>
          if hidden then
            if readAt next i != 0 && readAt next i != d then return none
            next := next.setIfInBounds i d
        | _ => pure ()
      | [_] => pure ()
      | _ => return none
  return some next

def state (g : Grid) (hidden : Bool) : State := Id.run do
  let mut board := g
  for _ in [:82] do
    let some next := roundStep board hidden | return .fail
    if board == next then
      return if board.contains 0 then .stall else .solved
    board := next
  return .timeout

end Matched
