"""Fresh extraction on a trusted checkout. Reuse #311's source pins."""
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from ..semantic.extract import REVISION, SOURCES, digest

HERE = Path(__file__).resolve().parent
PANEL = '9d40b24b4e73368de4573a0581b9b5eda94ad9be43d7bf0c6bea388887ca45bc'
BATCH = ('aspen', 'larch', 'hazel', 'cedar')


EXTRA = 'ee32f5cb44ed9295eb7447b1b0072f1a6b91e579b7cfc0374f41aeec06fb80a8'
MORE = ('juniper', 'elm')


def collect(ld, out, extra=False):
    if any(digest(ld / n) != v for n, v in SOURCES.items()):
        raise ValueError(f'Expected LeanDuet {REVISION}')
    if digest(HERE / 'Panel.lean') != PANEL:
        raise ValueError('Panel differs from PRE-6132')
    if 'version 4.19.0,' not in subprocess.check_output(['lean', '--version'], text=True):
        raise ValueError('Expected Lean 4.19.0')
    out.mkdir()
    sys.path.insert(0, str(ld))
    from server import project_benchmark_evidence
    with tempfile.TemporaryDirectory() as tmp:
        project = Path(tmp).resolve()
        (project / 'lakefile.toml').write_text('name = "orbit"\n[[lean_lib]]\nname = "Panel"\n')
        shutil.copyfile(HERE / 'Panel.lean', project / 'Panel.lean')
        file, pin, names = 'Panel.lean', PANEL, BATCH
        if extra:
            file, pin, names = 'Extra.lean', EXTRA, MORE
            if digest(HERE / file) != pin:
                raise ValueError('Extra changed')
            shutil.copyfile(HERE / file, project / file)
            with (project / "lakefile.toml").open("a") as lake:
                lake.write('[[lean_lib]]\nname = "Extra"\n')
            subprocess.run(['lake', 'build', 'Panel'], cwd=project, check=True)
        cases = [dict(label=n, declaration='OrbitLoop.' + n,
                      path=file, sha256=pin) for n in names]
        raw = project_benchmark_evidence(project, cases)
        src = out / 'raw.json'
        src.write_text(json.dumps(raw, sort_keys=True, ensure_ascii=False) + '\n')
        before = digest(src)
        subprocess.run([sys.executable, '-B', ld / 'scripts/proof_dependencies.py',
                        src, out / 'ports.json'], check=True)
        if digest(src) != before:
            raise ValueError('Source changed during projection')


if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Expected a trusted LeanDuet checkout and a new output directory')
    ld, out = (Path(arg).resolve() for arg in sys.argv[1:])
    collect(ld, out)
    collect(ld, out / 'extra', extra=True)
