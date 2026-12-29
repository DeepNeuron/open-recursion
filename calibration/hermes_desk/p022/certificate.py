"""Reconstruct the finite part of the Lean file and check the committed theorem text."""
import argparse
import shutil
import subprocess
from pathlib import Path

from . import structures as lab

HERE = Path(__file__).resolve().parent
MARK = "-- The finite certificate below is generated from the frozen tables."
STATES = "abcd"


def tup(items):
    return "(" + ",".join(items) + ")"


def seq(items):
    return "[" + ",".join(items) + "]"


def bit(x):
    return ("false", "true")[int(x)]


def code(s):
    if len(s) == 8:
        return tup([code(s[:4]), code(s[4:])])
    return tup(map(bit, s))


def quad(s):
    return tup(STATES[int(x)] for x in s)


def definition(name, spec):
    if "rows" in spec:
        rows = tup(map(quad, spec["rows"]))
        anchors = seq(tup([STATES[x], bit(y)]) for x, y in spec["anchors"])
        op = {"xor": "Bool.xor", "or": "Bool.or"}[spec["target"]]
        return f'def {name} : Mon := ⟨{rows}, {STATES[spec["unit"]]}, {op}, {anchors}⟩'
    fine = [quad(v) for _, v, _ in spec["edges"]]
    coarse = [{"01": "id", "10": "Bool.not"}[v] for _, _, v in spec["edges"]]
    args = ", ".join([*fine, *coarse, STATES[spec["anchor"]]])
    return f"def {name} : Rig := ⟨{args}⟩"


def finite():
    lines = [MARK, "set_option maxRecDepth 10000", "set_option maxHeartbeats 3000000",
             "def preparations : List (List S) := " +
             seq(seq(STATES[i] for i in t) for t in lab.PREPARATIONS)]
    for case in lab.CASES:
        mon = case in lab.MONOIDS
        for order in lab.ORDERS:
            name = f"{case}_{order}"
            lines.extend(["", definition(name, lab.instrument(case, order))])
            if mon:
                lines.append(f"theorem laws_{name} : isMonoid {name} = true := by decide +kernel")
            table = "codes.filter (hom" if mon else "pairs.filter (commutes"
            values = lab.solutions(case, order)
            lines.extend([f"theorem classify_{name} : {table} {name}) =",
                          f"    {seq(map(code, values))} := by decide +kernel"])
            if case in lab.UNIQUE and order == "native":
                term = (f"predictedProducts {name} {code(values[0])} preparations" if mon else
                        f"predictedPaths {name} {code(values[0])}")
                clean = seq(map(bit, lab.measurements(case)))
                fault = seq(map(bit, lab.fault(case)))
                lines.extend([f"theorem predict_{case} : {term} =",
                              f"    {clean} := by decide +kernel",
                              f"theorem mismatch_{case} : {term} ≠",
                              f"    {fault} := by decide +kernel"])
    lines.extend(["", "-- A nonconstant but incorrect R map is invisible to forecasts starting on L.",
                  "def impostor : Code × Code := ((false,true,true,false),(false,false,true,true))",
                  "theorem right_numbers_wrong_square :",
                  "    predictedPaths cycle_native impostor =",
                  "      [true,false,false,true,false,true,true,false] ∧",
                  "    commutes cycle_native impostor = false ∧",
                  "    get impostor.2 (get cycle_native.f a) ≠ cycle_native.F (get impostor.1 a)",
                  "    := by decide +kernel"])
    lines.extend(["", "-- Actual drafts from charts and scanner on switch/native, verified after collection.",
                  "def observedDraft : Code × Code := ((false,true,false,true),(false,true,false,true))",
                  "theorem live_counterexample :",
                  "    predictedPaths switch_native observedDraft =",
                  "      [false,true,false,true,true,false,true,false] ∧",
                  "    commutes switch_native observedDraft = false ∧",
                  "    get observedDraft.2 (get switch_native.f a) = false ∧",
                  "    switch_native.F (get observedDraft.1 a) = true := by decide +kernel"])
    return "\n".join([*lines, "", "end Discovery", ""])


def check(lean):
    source = HERE / "Structure.lean"
    if not source.read_text().endswith(finite()):
        raise ValueError("Lean certificate does not match the panel and solutions")
    version = subprocess.check_output([lean, "--version"], text=True)
    if "version 4.19.0," not in version:
        raise ValueError("Use Lean 4.19.0")
    subprocess.run([lean, "-DwarningAsError=true", str(source)], check=True)
    print("Lean verified 20 classifications, 6 predictions and 6 mismatches.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default=shutil.which("lean") or "lean")
    check(parser.parse_args().lean)
