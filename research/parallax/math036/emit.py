"""Rational witnesses for separate integer checks in Lean."""
from math import lcm
from audit import BIASES, ROOTS, dual

print('namespace Inputs')
for d in [9,11,13,33,35]:
    c = dual(d)
    den = lcm(*(x.denominator for x in c))
    print(f'def den{d} : Nat := {den}')
    print(f'def coeff{d} : List Nat :=', [int(den*x) for x in c])
    if d in ROOTS:
        print(f'def zeros{d} : List Nat :=', ROOTS[d])
for j, rows in BIASES.items():
    print(f'def biases{j} : List (Nat × Nat) :=', list(map(tuple, rows)))
print('end Inputs')
