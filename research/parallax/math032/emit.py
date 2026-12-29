"""Emit only the integer data used by the kernel checks."""
from contextlib import redirect_stdout
from io import StringIO
from pathlib import Path
import json
import runpy

here = Path(__file__).resolve().parent
with redirect_stdout(StringIO()):
    render = runpy.run_path(str(here.parent/'math029/emit.py'))['row']
rows = json.loads((here/'weighted.json').read_text())
nodes, local = json.loads((here/'labels.json').read_text())
print('import Rules\nnamespace Network\nopen Joint')
for i, (w, row) in enumerate(rows):
    print(f'def r{i} : List Nat × Rule := ({list(map(int,w))},{render(row)})')
print('def rows := ['+', '.join(f'r{i}' for i in range(len(rows)))+']')
print('def nodes : List (List Nat × Nat × Nat) := [')
print(',\n'.join(f'({list(map(int,a))},{int(x)},{int(y)})' for a,x,y in nodes)+']')
print('def localData : List (Nat × Nat × Nat × Nat) := [')
print(',\n'.join(f'({int(i)},{int(j)},{int(x)},{int(y)})' for i,j,x,y in local)+']')
print('end Network')
