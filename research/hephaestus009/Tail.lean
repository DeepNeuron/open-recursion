import Std

namespace Tail

def fact : Nat → Nat
  | 0 => 1
  | n+1 => (n+1) * fact n

def term (x j : Nat) :=
  (fact 256 / (fact j * fact (256-j))) * x^(256-j) * (80000-x)^j

-- Sum by the number of matches j, independently of Python's recurrence.
def upto (x : Nat) : Nat → Nat
  | 0 => term x 0
  | j+1 => upto x j + term x (j+1)

set_option maxRecDepth 4096
set_option maxHeartbeats 4000000
theorem bracket :
    100 * upto (7*4170) 144 < 80000^256 ∧
    80000^256 ≤ 100 * upto (7*4171) 144 := by decide +kernel

-- Separate exploratory bound for the running average, multiplier 3/2.
theorem drift :
    100 * 2^112 * (160000 + 7*3949)^256 < 3^112 * 160000^256 ∧
    3^112 * 160000^256 ≤ 100 * 2^112 * (160000 + 7*3950)^256 := by decide

end Tail

#print axioms Tail.bracket
#print axioms Tail.drift
