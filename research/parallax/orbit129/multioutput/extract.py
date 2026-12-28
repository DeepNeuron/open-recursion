"""Run in a fresh process with a trusted LeanDuet PR #182 checkout."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from ..semantic.extract import SOURCES, digest

HERE = Path(__file__).resolve().parent
PIN = '9557610c428bfeb0db3030be4f7979d5b3cf86f6'
BOUNDARY = '60720c5844a1b86442018da72cc973ac169162cf2263abf4fd1becd453e1f03c'
PANEL = 'e8cd74ca887ead8eb288984e2efb4c74bc69d81c4d1e4caa123d320a6a909aff'
BATCHES = (('oak', 'ash', 'elm'), ('fir', 'yew', 'bay'), ('birch', 'twice', 'chain'))


def collect(ld, out):
    for name, expected in {**SOURCES, 'scripts/proof_boundary.py': BOUNDARY}.items():
        if digest(ld / name) != expected:
            raise ValueError(f'Expected {name} at {PIN}')
    if digest(HERE / 'Panel.lean') != PANEL:
        raise ValueError('Panel differs from PRE-6134')
    if 'version 4.19.0,' not in subprocess.check_output(['lean', '--version'], text=True):
        raise ValueError('Expected Lean 4.19.0')
    out.mkdir()
    sys.path.insert(0, str(ld))
    from server import project_benchmark_evidence

    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp).resolve()
        (root / 'lakefile.toml').write_text('name = "orbit"\n[[lean_lib]]\nname = "Panel"\n')
        shutil.copyfile(HERE / 'Panel.lean', root / 'Panel.lean')
        for i, names in enumerate(BATCHES):
            selectors = [dict(label=n, declaration=('Reentry.' if n == 'chain' else 'TwoOutputs.') + n,
                              path='Panel.lean', sha256=PANEL) for n in names]
            raw = project_benchmark_evidence(root, selectors)
            path = out / f'raw{i}.json'
            path.write_text(json.dumps(raw, sort_keys=True, ensure_ascii=False) + '\n')
            subprocess.run([sys.executable, '-B', ld / 'scripts/proof_dependencies.py',
                            path, out / f'ports{i}.json'], check=True)
            print(path.name, digest(path), flush=True)


if __name__ == '__main__':
    collect(*(Path(arg).resolve() for arg in sys.argv[1:]))
