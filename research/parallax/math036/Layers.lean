import Inputs

namespace Layers
open Inputs
set_option maxRecDepth 12000
set_option maxHeartbeats 90000000

-- j! times the character sum. Python uses the binomial definition.
def monic (x : Int) : Nat → Int × Int
  | 0 => (1,0)
  | j+1 =>
    let (u,v) := monic x j
    (x*u - (j : Int)*(442-j : Nat)*v, u)

def fall : Nat → Nat
  | 0 => 1
  | j+1 => (441-j)*fall j

def value (j : Nat) (xs : List Int) :=
  (xs.map fun x => (monic x j).1).sum

def act (xs : List (List Int)) (cs : List Nat) (j : Nat) :=
  (2:Int)^(j-1) * ((xs.zip cs).map fun (g,c) => (c:Int)*value j g).sum

def exactRule (xs : List (List Int)) (cs : List Nat) (den : Nat) : Bool :=
  0 < den && xs.length == cs.length && (cs.all (· > 0)) &&
    (List.range cs.length).all fun i =>
      act xs cs (2*i+1) == (if i == 0 then (den*441 : Nat) else 0 : Int)

abbrev gain (xs : List (List Int)) (cs : List Nat) (den j num scale : Nat) :=
  (act xs cs j).natAbs * scale < num * den * fall j

def steps (zs : List Nat) : List (List Int) :=
  [[441]] ++ zs.map fun (x : Nat) => [(x:Int)-2,-(x:Int)]

def good (zs : List Nat) := zs.all fun x => 3 ≤ x && x ≤ 441 && x%2 == 1

theorem signOnly :
    exactRule [[77],[-221],[337],[-415],[441]] coeff9 den9 = true ∧
    1000000*coeff9.sum < 8217917*den9 := by decide +kernel

theorem monotone13 :
    good zeros13 = true ∧ coeff13.length = 7 ∧
    exactRule (steps zeros13) coeff13 den13 = true ∧
    100000*(coeff13.headD 0) < 460131*den13 := by decide +kernel

theorem monotone33 :
    good zeros33 = true ∧ coeff33.length = 17 ∧
    exactRule (steps zeros33) coeff33 den33 = true ∧
    1000000*(coeff33.headD 0) < 9215273*den33 ∧
    gain (steps zeros33) coeff33 den33 35 1808 1 ∧
    gain (steps zeros33) coeff33 den33 37 66967 1 ∧
    gain (steps zeros33) coeff33 den33 39 1342234 1 := by decide +kernel

theorem monotone35 :
    good zeros35 = true ∧ coeff35.length = 18 ∧
    exactRule (steps zeros35) coeff35 den35 = true ∧
    1000000*(coeff35.headD 0) > 9565132*den35 := by decide +kernel

def drops : List (List Int) :=
  [[65],[305],[433],[-193],[431,-433],[65,-193,305,-381,433,-441]]

theorem variation :
    exactRule drops coeff11 den11 = true ∧
    gain drops coeff11 den11 13 4578465 1000000 ∧
    (coeff11[4]?.getD 0) ≤ (coeff11[5]?.getD 0) ∧
    9269229*10^8*den11 >
      10^14*(coeff11.take 4).sum + 4578465*8*den11 +
      702925*5*10^8*(coeff11[5]?.getD 0) := by decide +kernel

theorem phaseMargin :
    9215273*10^14 + 1808*25*10^14 + 66967*10^8 + 1342234 <
    9269229*10^14 := by decide +kernel

end Layers
#print axioms Layers.signOnly
#print axioms Layers.monotone13
#print axioms Layers.monotone33
#print axioms Layers.monotone35
#print axioms Layers.variation
#print axioms Layers.phaseMargin
