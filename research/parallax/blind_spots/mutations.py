"""Supplementary negative controls. Require each variant to run and disagree."""
import subprocess
import sys
import tempfile
from pathlib import Path

EDITS = [
    ('≤ k then', '< k then'),
    ('es.findIdx (· ≤ t)', 'es.findIdx (· ≤ t * 0)'),
    ('let gs := grouped p ms', 'let gs := grouped (p.map (· * 0)) ms'),
    ('g.foldl (· &&& ·) 7', 'g.foldl (· ||| ·) 0'),
    ('if lib.testBit i then', 'if lib.testBit i && i != 0 then'),
    ('ms.foldl (· &&& ·) 7 == 0', 'true'),
    ('q.testBit i', 'q.testBit (i%3)'),
    ('gs.map fun g => misses g k).sum', 'gs.map fun g => misses g k).foldl max 0'),
]


def main():
    root = Path(__file__).resolve().parent
    source = (root / 'Replay.lean').read_text()
    reference = subprocess.check_output([sys.executable, str(root / 'oracle.py'), 'rows']).splitlines()
    with tempfile.TemporaryDirectory() as tmp:
        for i, (old, new) in enumerate(EDITS):
            if source.count(old) != 1:
                raise ValueError(old)
            path = Path(tmp) / f'Mutant{i}.lean'
            path.write_text(source.replace(old, new))
            rows = subprocess.check_output(['lean', '-DwarningAsError=true', '--run', str(path)]).splitlines()
            count = sum(x != y for x, y in zip(rows, reference, strict=True))
            if len(rows) != 2401 or not count:
                raise ValueError(f'control {i} failed')
            print(i, count, flush=True)


if __name__ == '__main__':
    main()
