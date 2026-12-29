import Init

namespace Layers

-- Seven-bit control. k1 and k3 sum all characters of sizes 1 and 3
-- at each layer. The displayed Newton identity clears a factor of six.
def k1 (x : Nat) : Int := 7 - 2*(x:Int)
def k3 (x : Nat) : Int := ((k1 x)^3 - 19*k1 x)/6
def h (x : Nat) : Int := k1 x + k3 x
def weights : List Int := [1,7,21,35,35,21,7,1]

set_option maxRecDepth 8000
set_option maxHeartbeats 3000000

-- The input is k1 cubed divided by 343. The separator is h/42.
theorem cubic :
    ((List.range 8).filter fun x => ((k1 x)^3)^2 == 343^2) = [0,7] ∧
    h 0 = 42 ∧ h 7 = -42 ∧
    ((List.range 8).all fun x => 6*k3 x == (k1 x)^3-19*k1 x) = true ∧
    (7:Int)*42*6 = 42^2 ∧ (1:Int)*3 + 15 = 6*3 := by
  decide +kernel

def weighted (p : Nat → Int) :=
  ((List.range 8).zipWith (fun x w => p x * (w:Int)) weights).sum

theorem saving :
    weighted (fun x => (k1 x)^3) = 0 ∧ weighted h = 0 ∧
    weighted (fun x => (h x)^2) = 128*42 ∧
    6*7*weighted (fun x => (k1 x)^6) > 128*343^2 := by
  decide +kernel

-- Four-bit witness. The separator is a constant plus the level-two sum
-- divided by four. The signed layer law has numerator [1,0,-2,0,1].
def pairSum (x : Nat) : Int := ((4-2*(x:Int))^2 - 4)/2
def g (x : Nat) : Int := pairSum x - 2
theorem quadratic :
    (List.range 5).map g = [4,-2,-4,-2,4] ∧
    pairSum 0 - 2*pairSum 2 + pairSum 4 = 16 ∧
    (4:Int)*6*2 = 3*4^2 ∧ (3:Int)*3*2^2 = 2*2*3^2 := by
  decide +kernel

end Layers
#print axioms Layers.cubic
#print axioms Layers.saving
#print axioms Layers.quadratic
