"""Supply rational witnesses, addresses and matching lists to the Lean checker."""
from math import lcm
from audit import read, weights, patch, POOL, ROUTE


def parts(name, kind, data, size=12):
    ids = []
    for i in range(0, len(data), size):
        ids.append(f'{name}{i}')
        print(f'def {name}{i} : List ({kind}) := ['+', '.join(data[i:i+size])+']')
    print(f'def {name} : List ({kind}) := ['+', '.join(ids)+'].flatten')


def emit():
    print('namespace Inputs\nset_option maxRecDepth 10000\nset_option maxHeartbeats 50000000')
    out = []
    for lo, n, xs in read('nodes'):
        w = weights(n, xs)
        d = lcm(*(c.denominator for c in w))
        out.append(f'({lo},{n},{d},{list(zip(xs, [int(c*d) for c in w]))})')
    parts('rules', 'Nat × Nat × Nat × List (Int × Int)', out, 2)
    pts, stars = patch()
    # Address lookups use 21 short rows to keep kernel reductions small.
    cells = [(list(p), list(stars[i][0]) if i in stars else []) for i,p in enumerate(pts)]
    for i in range(21):
        print(f'def row{i} : List (List Int × List Int) :=', cells[21*i:21*(i+1)])
    print('def grid : List (List (List Int × List Int)) := ['+
          ','.join(f'row{i}' for i in range(21))+']')
    parts('stars', 'Nat × List Int × List Nat × List Nat',
          [str((i, list(p), ns, rim)) for i, (p, ns, rim) in stars.items()], 4)
    print('def pool : List Nat :=', list(POOL))
    print('def routes : List (Nat × Nat × Nat) :=', list(ROUTE))
    rows = read('pairs')
    print("""def unpack : Nat → Nat → List (Nat × Nat)
  | 0, _ => []
  | n+1, k => (k/1000%1000,k%1000)::unpack n (k/1000000)""")
    for tag, group in [('far', rows[:4]), ('near', rows[4:20]), ('wide', rows[20:])]:
        print(f'def {tag} : List (List (Nat × Nat)) := [')
        print(',\n'.join(f'unpack {len(row)} '+str(sum((1000*i+j)*1000000**k for k,(i,j) in enumerate(row))) for row in group)+']')
    print('end Inputs')


if __name__ == '__main__':
    emit()
