"""Translate the integer tables. All mathematical checks run separately."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
from math import cos, pi
import runpy

here = Path(__file__).resolve().parent
with redirect_stdout(StringIO()):
    row = runpy.run_path(str(here.parent/'math029/emit.py'))['row']


def read(name):
    return json.loads((here/(name+'.json')).read_text())


print('import Rules\nnamespace Extra\nopen Joint')
rules = read('pairs')
for i, data in enumerate(rules):
    print(f'def row{i} : Rule := {row(data)}')
print('def pairs : List Rule := ['+', '.join(f'row{i}' for i in range(len(rules)))+']')
print('def challenge : Rule := '+row(read('challenge')))
print('def transfer : Rule := '+row(read('transfer')))
print('def liftData : List (List Nat × Nat) := [')
print(',\n'.join(f'({list(map(int, a))},{int(v)})' for a, v in read('lift'))+']')


def single(a):
    counts = [40*x for x in a]
    counts[a.index(max(a))] += 1
    grids = [[n-2*round(n*(1-cos(pi*j/r))/2) for j in range(r+1)]
             if r else [n % 2] for n, r in zip(counts, a)]
    return [[a], [], counts, grids, 1, []]


print('def singles : List Rule := [')
print(',\n'.join(row(single(a)) for a, _ in read('lift')
                 if sum(i*r for i, r in enumerate(a)) == 15)+']')
print('end Extra')
