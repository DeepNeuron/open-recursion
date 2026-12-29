"""Render the integers checked by Lean. Only decimal integers enter the source."""
from audit import HERE, routing

p, d = routing()
assert d == 441**21*10**8
print('import Routing\nnamespace Routing')


def emit(name, kind, rows):
    print(f'def {name} : List ({kind}) := [')
    print(',\n'.join('  ('+','.join(map(str, row))+')' for row in rows)+']')


emit('candidate', 'Term', [(*key, value) for key, value in sorted(p.items())])
p, d = routing(3)
assert d == 441**21*10**8
emit('cubic', 'Term', [(*key, value) for key, value in sorted(p.items())])
for name in ('cap88', 'quadratic'):
    head, *body = (HERE/(name+'.txt')).read_text().splitlines()
    print(f'def {name}Lam : Int := {int(head)}')
    emit(name, 'Node', [tuple(map(int, line.split())) for line in body])
emit('samples', 'Int × Int × Nat × Nat × Int',
     [tuple(map(int, line.split())) for line in (HERE/'phase.txt').read_text().splitlines()])
print('end Routing')
