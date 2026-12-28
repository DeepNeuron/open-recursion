"""Rational certificate data for Lean. Geometry and quadrature are rechecked."""
from math import lcm, prod
from audit import NODES350, CASES, weights, Q, sun


def scaled(values):
    den = lcm(*(x.denominator for x in values))
    return den, [int(den*x) for x in values]


def emit():
    print('namespace Data')
    d, w = scaled(weights(350, NODES350))
    print(f'def den350 : Nat := {d}')
    print('def rule350 : List (Int × Int) :=', list(zip(NODES350, w)))
    print('def rules : List (Nat × Nat × Nat × List (Int × Int)) := [')
    rows = []
    for m, (nodes, gap, _) in CASES.items():
        n = 441-8*m
        d, w = scaled(weights(n, nodes))
        rows.append(f'({m}, {gap}, {d}, {list(zip(nodes, w))})')
    print(',\n'.join(rows)+']')
    coeff = [Q(1 if c > 0 else -1, x*prod(x*x-y*y for y in nodes if x != y))
             for x, c in zip(nodes, w)]
    den, values = scaled(coeff)
    print(f'def denom : Nat := {den}')
    print(f'def poly : List (Int × Int) := {list(zip(nodes, values))}')
    pts = sun.patch()
    print('def pts : List (Nat × (Int × Int) × (Int × Int)) :=',
          [(int(s), p[:2], p[2:]) for s, p in pts])
    for m, groups, _, _ in sun.layouts(pts):
        print(f'def bands{m} : List (List Nat) :=', list(map(list, groups)))
    print('end Data')


if __name__ == '__main__':
    emit()
