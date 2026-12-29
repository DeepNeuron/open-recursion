"""provenance: author=chatgpt; model=gpt-6.2; date=2026-12-27; limitation_origin=unknown.
Author negative controls; not independent, not an exhaustive mutation battery.
"""
import os
import pathlib
import subprocess
import tempfile
import sys

root = pathlib.Path(__file__).resolve().parent
lean = os.environ.get("LEAN", "lean")
source = (root / "Debt.lean").read_text().split("\ndef core", 1)[0] + "\nend CIP003\n"
cases = (root / "Conformance.lean").read_text()
mutations = [
    ("audit-resets", "some {o with revision := r + 1}", "some {o with revision := r + 1, remaining := 0}"),
    ("transfer-resets", "some {o with holder := dest, revision := r + 1}", "some {o with holder := dest, revision := r + 1, remaining := 0}"),
    ("unreviewed-remediation", "c.independent = true", "True"),
    ("reused-evidence", "c.evidence ∉ used", "True"),
    ("no-coverage", "r.coverage && r.mandate", "r.mandate"),
    ("no-oversight", "r.timeBound && r.oversight", "r.timeBound"),
]
with tempfile.TemporaryDirectory() as tmp:
    cwd = pathlib.Path(tmp)
    (cwd / "Conformance.lean").write_text(cases)
    env = dict(os.environ, LEAN_PATH=tmp)
    def run(name, args):
        return subprocess.run([lean, *args], cwd=cwd, env=env, capture_output=True, text=True)
    def build(s):
        (cwd / "Debt.lean").write_text(s)
        result = run("model", ["-o", "Debt.olean", "Debt.lean"])
        if result.returncode:
            raise RuntimeError(result.stdout + result.stderr)
    build(source)
    base = run("baseline", ["Conformance.lean"])
    if base.returncode:
        raise RuntimeError(base.stdout + base.stderr)
    failures = []
    for name, before, after in mutations:
        assert source.count(before) == 1, name
        build(source.replace(before, after))
        result = run(name, ["Conformance.lean"])
        detected = result.returncode != 0 and "decide" in result.stdout
        print(name, "detected" if detected else "not detected", flush=True)
        if not detected:
            failures.append(name)
    sys.exit(bool(failures))
