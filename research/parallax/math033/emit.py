"""Emit integer inputs only. Lean checks their defining finite properties."""
from math import lcm, prod
from audit import X, Y, cases, weights

print('namespace Colors')
print('set_option maxHeartbeats 10000000')
print('set_option maxRecDepth 6000')
for n, xs in [(350, X), (351, Y)]:
    w = weights(n, xs)
    d = lcm(*(x.denominator for x in w))
    print(f'def d{n} : Nat := {d}')
    print(f'def w{n} : List (Int × Int) := ['+
          ','.join(f'({x},{int(c*d)})' for x,c in zip(xs,w))+']')
ds = [x*prod(x*x-y*y for y in Y if y != x) for x in Y]
common = lcm(*ds)
print(f'def interpDen : Nat := {common}')
print('def coeff : List (Int × Int) := ['+
      ','.join(f'({x},{(-1)**j*common//d})' for j,(x,d) in enumerate(zip(Y,ds)))+']')
for name, pts, colors, _, c, i, _ in cases():
    groups = [[j for j,v in enumerate(colors) if v == k] for k in range(c)]
    print(f'def {name} : List (List Int) := [')
    print(',\n'.join(str(list(p)) for p in pts)+']')
    print(f'def {name}Pairs : List (Nat × Nat) := ['+
          ','.join(f'({a},{b})' for g in groups if len(g) > 1 for a,b in [g])+']')
    print(f'def {name}Center : Nat := {i}')
print('end Colors')
