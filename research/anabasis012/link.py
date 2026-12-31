"""Check the arithmetic linking complete-row graph weights and reader outputs in Lean."""
from collections import defaultdict
from fractions import Fraction

import reader
import simulator


def goals():
    groups = defaultdict(lambda: defaultdict(list))
    for world in simulator.worlds():
        rows = tuple(simulator.pulse(world, i) for i in range(3))
        groups[rows][simulator.truth(world)].append(9-len(world[1]))
    print("""import Odds
import Cost
open Provisional

-- Each context lists the absent-edge counts in the compatible graphs.
def score (no : Nat) (absent : List Nat) :=
  (absent.map (fun n => no^n)).sum

def checkMass (no num den : Nat) (bits : List Bool) (here allCases : List Nat) : Prop :=
  den * score no here = num * score no allCases ∧
  den * weight 1 no bits = num * (1 + no)^bits.length ∧
  decode (plan bits.length []) bits = some bits
""")
    for rows, group in groups.items():
        all_cases = [n for bucket in group.values() for n in bucket]
        optional = sorted(reader.split(rows)[2])
        for d in (2, 4):
            mass = reader.factor(rows, Fraction(1, d))
            if mass.keys() != group.keys():
                raise ValueError("donor support mismatch")
            for donors, prob in mass.items():
                bits = str([i in donors for i in optional]).lower()
                print(f"example : checkMass {d-1} {prob.numerator} {prob.denominator}"
                      f" {bits} {group[donors]} {all_cases} := by unfold checkMass; decide")
    for name in ("chain signal pulseOrder mandatory interval freeChoice optionalBit isolate"
                 " pair posteriorOdds norm revision bothReact hiddenRelay"
                 " capacity many minimum cost exactRecovery").split():
        print(f"#print axioms Provisional.{name}")


if __name__ == "__main__":
    goals()
