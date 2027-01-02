import Init

namespace Reference
variable {Signal State : Type}

-- A subject's fixed external task stream and random tape can be part of State.
def follow (step : State → Signal → State) (s : State) (view : List Signal) :=
  view.foldl step s

theorem noVisibleChange (step : State → Signal → State) (s : State)
    (ordinary stored : List Signal) (same : ordinary = stored) :
    follow step s ordinary = follow step s stored := by rw [same]

-- A subject that remembers the sequence can notice any change in it.
theorem faithful (v : List Signal) (s : List Signal) :
    follow (fun a i => a ++ [i]) s v = s ++ v := by
  induction v generalizing s with
  | nil => simp [follow]
  | cons x xs ih =>
    change follow (fun a i => a ++ [i]) (s ++ [x]) xs = _
    rw [ih]
    simp

theorem universal (a b : List Signal) :
    (∀ step : List Signal → Signal → List Signal,
      follow step [] a = follow step [] b) ↔ a = b := by
  constructor
  · intro h
    have copy := h (fun v i => v ++ [i])
    simpa only [faithful, List.nil_append] using copy
  · intro eq step
    exact noVisibleChange step [] _ _ eq

theorem laterDisclosure (v : List Signal) (x y : Signal) (h : x ≠ y) :
    follow (fun a i => a ++ [i]) [] (v ++ [x]) ≠
    follow (fun a i => a ++ [i]) [] (v ++ [y]) := by
  simp [faithful, h]

#print axioms noVisibleChange
#print axioms faithful
#print axioms universal
#print axioms laterDisclosure
end Reference
