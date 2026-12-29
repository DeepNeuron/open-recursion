"""Bind Lean to the panel, frozen programs, and actual per-instrument hit counts."""
import argparse
from pathlib import Path
import shutil
import subprocess
import tempfile

from . import benchmark as b, lab, protocol as p

MARK = "-- Generated panel"
SOURCE = p.HERE / "Representation.lean"


def expression(form):
    return "(" + form[0] + " " + " ".join(str(lab.PINS.index(i)) for i in form[1:]) + ")"


def program(coords):
    if len(coords) < 2:
        return "none"
    keys = ["".join(bits) for bits in zip(coords[0][2], coords[1][2])]
    decode = [keys.index(f"{i:02b}") for i in range(4)]
    return f"(some ({expression(coords[0][1])}, {expression(coords[1][1])}, {decode}))"


def finite(report):
    lines = [MARK, "set_option maxRecDepth 8000", "set_option maxHeartbeats 3000000"]
    for case in lab.FAMILIES:
        rows = [[(int(x, 2), lab.MODES.index(y)) for x, y in lab.panel(case, n)]
                for n in lab.PHASES]
        for n, table in enumerate(rows):
            lines.append(f"def {case}_{n} : List Row := {table}")
        lines.append(f"def {case}_panel := [{', '.join(f'{case}_{n}' for n in lab.PHASES)}]")
        if case == lab.SEALED:
            for n, table in enumerate(rows):
                x = table[0][0]
                lines.extend([f"theorem blocked_{n} (f : Nat → Nat) :",
                              f"    ¬ ∀ r ∈ sealed_{n}, f r.1 = r.2 :=",
                              f"  collision (x := {x}) (a := 0) (b := 1) (by decide +kernel)",
                              "    (by decide +kernel) (by decide +kernel) f"])
        else:
            a, d, _ = lab.BANKS[case]
            lines.extend([f"theorem possible_{case} :",
                          f"    {case}_panel.map (hits (some ({expression(a)}, {expression(d)}, "
                          "[0,1,2,3]))) = [16,16,16,16] := by decide +kernel"])
        for arm in p.ARMS:
            result = report["stages"][-1][arm]["cases"][case]
            scores = [16 if result["fitted"] else 0, *result["hits"]]
            lines.extend([f"theorem check_{case}_{arm} :",
                          f"    {case}_panel.map (hits {program(result['coords'])}) = {scores} :=",
                          "  by decide +kernel"])
    lines.extend(["", "-- Post hoc comparison of two recorded first coordinates.",
                  "theorem dawn_alias :",
                  "    (dawn_0.all fun r => eval r.1 (P 1 3 4) == eval r.1 (R 3)) = true ∧",
                  "    (dawn_2.all fun r => eval r.1 (P 1 3 4) != eval r.1 (R 3)) = true ∧",
                  "    dawn_panel.map (hits (some (R 3, R 0, [0,2,1,3]))) = [16,16,16,16] :=",
                  "  by decide +kernel"])
    return "\n".join([*lines, "", "end Representation", ""])


def render(report):
    return SOURCE.read_text().split(MARK, 1)[0] + finite(report)


def check(lean="lean"):
    if SOURCE.read_text() != render(b.score()):
        raise ValueError("Lean panel differs from the recorded programs")
    exe = Path(shutil.which(lean) or lean).absolute()
    if "version 4.19.0," not in subprocess.check_output([exe, "--version"], text=True):
        raise ValueError("Use Lean 4.19.0")
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([exe, "-DwarningAsError=true", SOURCE], cwd=tmp, check=True)
    print("Verified transfer, 18 live outcomes, eight feasible families and four obstructions.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--lean", default="lean")
    check(parser.parse_args().lean)
