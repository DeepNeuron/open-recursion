"""Supplementary fault injection. Mutants must compile and run to count."""
from pathlib import Path
import subprocess
import sys
import tempfile
import os

ROOT = Path(__file__).resolve().parent
EDITS = [
    ('Replay', 'a.isEmpty || b.isEmpty', 'a.isEmpty || !b.isEmpty'),
    ('Replay', 'shared ms a && shared ms b', 'shared ms a || shared ms b'),
    ('Replay', 'blocks.length == k', 'blocks.length != k'),
    ('Replay', 'p.testBit i == p.testBit j', 'p.testBit i != p.testBit j'),
    ('Replay', 'then return 0 else return 2', 'then return 0 else return 0'),
    ('Replay', 'score stress (Prod.snd', 'score routine (Prod.snd'),
    ('TransferReplay', 'min 1 (offset j)', 'min 2 (offset j)'),
    ('TransferReplay', 'offset j == 1', 'offset j == 2'),
]


def main():
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, LEAN_PATH=tmp)
        for base in ('Concept', 'Matched'):
            subprocess.run(['lean', '-o', str(Path(tmp) / f'{base}.olean'), f'{base}.lean'],
                           check=True, cwd=ROOT, env=env)
        reference = {key: subprocess.check_output([sys.executable, str(ROOT / name), 'rows']).splitlines()
                     for key, name in [('Replay','oracle.py'), ('TransferReplay','transfer.py')]}
        for i, (key, old, new) in enumerate(EDITS):
            src = (ROOT / (key + '.lean')).read_text()
            if src.count(old) != 1:
                raise ValueError(old)
            mutant = Path(tmp) / f'Mutant{i}.lean'
            mutant.write_text(src.replace(old, new))
            rows = subprocess.check_output(['lean','-DwarningAsError=true','--run',str(mutant)],
                                           cwd=ROOT, env=env).splitlines()
            count = sum(a != b for a, b in zip(rows, reference[key], strict=True))
            if not count:
                raise ValueError(f'undetected variant {i}')
            print(i, count, flush=True)


if __name__ == '__main__':
    main()
