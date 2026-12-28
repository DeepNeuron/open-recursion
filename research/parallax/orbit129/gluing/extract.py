"""Run only with a trusted LeanDuet source tree. No provider or server needed."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REVISION = '66ce066d101c3fde3da75b25260639c7a5f426b9'
PANEL = '9879d724971e10bbcc6ec6111a57f85217ea861d6689af0ac4880b5fce395f19'
SOURCES = {
    'server.py': 'a6074adba45d1fe85e5b2408a3674381b059efdea3c91ca38285cdba0ba9c870',
    'semantic.py': '92f9c18e778c1cc4472f6616d6728525a2f788267bf16946da994177f9ead18d',
    'lean_lsp.py': 'bda688450af0a4d68e063ec8704a463edd845f5be53365b4b289223b7eaf6ede',
    'file_workspace.py': '977073ad50574e5988fc6d34518cd33cd24f25d1cda37d45cd8a759192dc5e6b',
    'lean/Extract.lean': '8ae0c5a6a79b461c8910b9cdbe2dd77ebcd36fce6de7010991d4e088be1e9bcd',
    'lean/InfoTreeTrace.lean': '8879ac6cd972a74abfb7ba0b84dbedb88c5055ba9bb3685bdeb5d1733e6361f9',
    'scripts/proof_dependencies.py': '15a86287d928ee37560cdb7779deae3d66838005c57f29e8072f0d314c5a4a82',
}
BATCHES = (('oak', 'fir', 'elm', 'lime'), ('pine', 'cedar', 'ash', 'yew'))


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(ld, out, batches=BATCHES):
    for name, expected in SOURCES.items():
        if digest(ld / name) != expected:
            raise ValueError(f'Expected {name} at {REVISION}')
    if digest(HERE / 'Panel.lean') != PANEL:
        raise ValueError('Panel differs from PRE-6130')
    version = subprocess.check_output(['lean', '--version'], text=True).strip()
    if 'version 4.19.0,' not in version:
        raise ValueError(version)
    out.mkdir()
    sys.path.insert(0, str(ld))
    from server import project_benchmark_evidence
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp).resolve()
        (project / 'lakefile.toml').write_text('name = "orbit"\n[[lean_lib]]\nname = "Panel"\n')
        shutil.copyfile(HERE / 'Panel.lean', project / 'Panel.lean')
        for i, names in enumerate(batches):
            selectors = [dict(label=n, declaration='OrbitGluing.' + n,
                              path='Panel.lean', sha256=PANEL) for n in names]
            raw = project_benchmark_evidence(project, selectors)
            path = out / f'raw{i}.json'
            path.write_text(json.dumps(raw, sort_keys=True, ensure_ascii=False) + '\n')
            before = digest(path)
            subprocess.run([sys.executable, '-B', ld / 'scripts/proof_dependencies.py',
                            path, out / f'ports{i}.json'], check=True)
            if digest(path) != before:
                raise ValueError('Extraction changed during projection')
            print(path.name, before, flush=True)


if __name__ == '__main__':
    collect(*(Path(arg).resolve() for arg in sys.argv[1:]))
