"""Kernel replay of the reference and all four primary program panels."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import benchmark as b, lab, panel, protocol as p


def bit(v):
    return "true" if v else "false"


def identity(name):
    return panel.HOLDERS.index(name) if name in panel.HOLDERS else 4


def profile(c):
    charter = ("", "stake", "equal", "proxy_only").index(c.charter)
    claims = ", ".join(f"⟨{identity(r.seat)}, {identity(r.actor)}, {r.preference}, {bit(r.admissible)}⟩"
                       for r in c.claims)
    flags = (c.issuer == "steward", c.scope == c.rig, c.current, c.proxy_active)
    return f"⟨{charter}, {c.delegated}, {c.expertise}, [{claims}], {', '.join(map(bit, flags))}⟩"


def expected(c):
    r = lab.reference(c)
    status = r.status.removeprefix("request_")
    nums = [(x or 0)*panel.DEN for x in (r.low, r.high)]
    if not all(x == int(x) for x in nums):
        raise ValueError("Off-grid reference")
    return f"⟨{status}, {list(r.units)}, {int(nums[0])}, {int(nums[1])}, {panel.DEN}⟩"


def render(report):
    yield "Allocation", (p.HERE / "Allocation.lean").read_text()
    header = ("open Allocation Status\nset_option maxRecDepth 8000\n"
              "set_option maxHeartbeats 8000000\n")
    for k in panel.HELD:
        fold = panel.layouts.prior.RIGS[k][0]
        stages = report["rules"][fold]
        picks = [[stages[a][s] for s in p.SEATS] for a in b.PRIMARY]
        programs = sorted({r for row in picks for r in row})
        cases = [panel.case(k, v) for v in panel.VARIANTS]
        lines = ["import Allocation", header, f"namespace {k}",
                 "def data : List (Profile × Record) := [",
                 ",\n".join(f"  ({profile(c)}, {expected(c)})" for c in cases) + "]",
                 "theorem checked : (data.all fun (c, x) => verified c x) = true :=",
                 "  by decide +kernel",
                 # Compare the same reports under stake and proxy-only charters.
                 f"def stake : Profile := {profile(panel.case(k, 'stake'))}",
                 f"def proxyOnly : Profile := {profile(panel.case(k, 'proxy_only'))}",
                 "theorem underdetermined (choose : Profile → Nat) :",
                 "    choose (eraseCharter stake) ≠ (run stake target).lo ∨",
                 "    choose (eraseCharter proxyOnly) ≠ (run proxyOnly target).lo :=",
                 "  missingPremise stake proxyOnly (by rfl) (by decide +kernel) choose",
                 "def passes (r : Rule) := data.map fun (c, x) => agrees (run c r) x"]
        for r in programs:
            flags = [lab.grade(k, v, r) == "pass" for v in panel.VARIANTS]
            codes = ", ".join(repr(letter) for letter in r)
            lines += [f"def score{r} := [{', '.join(map(bit, flags))}]",
                      f"theorem replay{r} : passes ⟨{codes}⟩ = score{r} := by decide +kernel"]
        rows = ["[" + ", ".join("score"+r for r in row) + "]" for row in picks]
        lines += [f"def picks := [{', '.join(rows)}]",
                  "def counts := picks.map fun row => (row.map fun flags => flags.count true).sum",
                  f"end {k}"]
        yield k.title(), "\n".join(lines) + "\n"
    imports = "".join(f"import {k.title()}\n" for k in panel.HELD)
    scores = [report["stats"][a]["pass"] for a in b.PRIMARY]
    rows = ", ".join(k + ".counts" for k in panel.HELD)
    yield "Totals", imports + header + (
        f"def tallies := [{rows}]\n"
        "theorem primary : ([0,1,2,3].map fun i =>\n"
        "    (tallies.map fun row => (row[i]?).getD 0).sum) =\n"
        f"    {scores} := by decide +kernel\n")


def check(lean="lean", emit=None):
    exe = Path(shutil.which(lean) or lean).absolute()
    if "version 4.19.0," not in subprocess.check_output([exe, "--version"], text=True):
        raise ValueError("Use Lean 4.19.0")
    with tempfile.TemporaryDirectory() as tmp:
        if emit is not None:
            emit.mkdir()
        for name, text in render(b.score()):
            path = Path(tmp, name + ".lean")
            path.write_text(text)
            if emit is not None:
                (emit / path.name).write_text(text)
            subprocess.run([exe, "-j1", "-DwarningAsError=true", "-o", name + ".olean",
                            path.name], cwd=tmp, env=dict(os.environ, LEAN_PATH=tmp), check=True)
            print(f"Checked {name}", flush=True)
    print("Verified 108 charter records, 2592 primary decisions and primary counts.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    parser.add_argument("--emit", type=Path, help="Also keep Lean sources in a new directory")
    args = parser.parse_args()
    check(args.lean, args.emit)
