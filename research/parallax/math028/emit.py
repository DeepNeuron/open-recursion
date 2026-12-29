"""Only lists of integer grid data are generated."""
import json
from pathlib import Path

rows = json.loads(Path(__file__).with_name('nodes.json').read_text())
print('import Phase\nnamespace Transport')
print('abbrev Entry := Nat × Nat × List Int')
print('def grids : List (List Entry) := [')
print(',\n'.join('  ['+', '.join(f'({int(r)},{int(n)},{list(map(int, xs))})'
                                for r, n, xs in zip(*row))+']' for row in rows))
print(']\nend Transport')
