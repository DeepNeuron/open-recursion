"""Translate only decimal integer data to Lean."""
from pathlib import Path
import json


def ints(xs):
    return str(list(map(int, xs)))


def row(data):
    group, pair, counts, grids, den, measurements = data
    direct = ','.join(f'({k},{int(counts[k])},{ints(grids[k])})'
                      for k in range(4) if k not in pair)
    joined = 'none'
    if pair:
        i, j = map(int, pair)
        obs = ','.join(f'({int(x)},{int(y)},{int(c)})' for x, y, c in measurements)
        joined = f'some ({i},{j},{int(counts[i])},{int(counts[j])},{int(den)},[{obs}])'
    return '(['+','.join(map(ints, group))+'],['+direct+'],'+joined+')'


print('import Rules\nnamespace Joint\nset_option maxHeartbeats 8000000')
for name in ('outer', 'high', 'low'):
    rows = json.loads(Path(__file__).with_name(name+'.json').read_text())
    for i, data in enumerate(rows):
        print(f'def {name}_{i} : Rule := {row(data)}')
    print(f'def {name} : List Rule := ['+', '.join(f'{name}_{i}' for i in range(len(rows)))+']')
print('end Joint')
