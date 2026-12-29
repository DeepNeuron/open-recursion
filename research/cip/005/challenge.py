"""provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown.
Author negative controls only; not independent.
"""
import os
import pathlib
import subprocess
import tempfile

root = pathlib.Path(__file__).resolve().parent
lean = os.environ.get("LEAN", "lean")
mod = 'Independence'
source = (root / (mod + ".lean")).read_text().split("\ntheorem ", 1)[0] + "\nend CIP005\n"
cases = (root / "Conformance.lean").read_text()
mutants = [('common-root-blind', 'rest.all (fun b => disjoint (roots a) (roots b)) && separate rest', 'separate rest'), ('human-omitted', 'c.human && c.authorized', 'c.authorized'), ('quorum-omitted', 'decide (2 ≤ cs.length) &&', 'true &&'), ('scope-omitted', 'c.id ≠ r.proposer ∧ c.scope = r.scope', 'c.id ≠ r.proposer')]
with tempfile.TemporaryDirectory() as tmp:
    cwd = pathlib.Path(tmp)
    (cwd / "Conformance.lean").write_text(cases)
    env = dict(os.environ, LEAN_PATH=tmp)
    def run(args):
        return subprocess.run([lean, *args], cwd=cwd, env=env, capture_output=True, text=True)
    def build(s):
        (cwd / (mod + ".lean")).write_text(s)
        r = run(["-o", mod + ".olean", mod + ".lean"])
        if r.returncode:
            raise RuntimeError(r.stdout + r.stderr)
    build(source)
    baseline = run(["Conformance.lean"])
    if baseline.returncode:
        raise RuntimeError(baseline.stdout + baseline.stderr)
    for name, before, after in mutants:
        assert source.count(before) == 1, name
        build(source.replace(before, after))
        r = run(["Conformance.lean"])
        assert r.returncode and "decide" in r.stdout, (name, r.stdout, r.stderr)
        print(name, "detected", flush=True)
