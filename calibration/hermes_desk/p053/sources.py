"""Build one Lean translation unit and the exact anonymous bodies given to readers."""
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ORBIT = HERE.parents[2] / "research/parallax/orbit129"
PAIR = ORBIT / "readings/Pair.lean"
FILES = [(PAIR, "pivot"), (ORBIT / "Named.lean", "pivotNamed"),
         (HERE / "ImageCalc.lean", "pivotImageCalc"), (PAIR, "pivotImage")]


def declaration(i):
    path, name = FILES[i]
    src = path.read_text().split(f"theorem {name} ", 1)[1]
    return src.split("\n\n", 1)[0].split("\nend Orbit", 1)[0]


def body(i):
    # One common signature. Neither the declaration name nor _onto reaches the model.
    return declaration(i).split("≤ R := by\n", 1)[1]


def unit():
    header = PAIR.read_text().split("theorem pivot ", 1)[0]
    decls = [declaration(i) for i in range(4)]
    sig = decls[0].split("≤ R := by\n", 1)[0]
    for i, d in enumerate(decls):
        if d.replace("_onto :", "onto :") != sig + "≤ R := by\n" + body(i):
            raise ValueError("inconsistent signature")
        header += f"theorem proof{i} " + d + "\n\n"
    for assumption in ("onto", "inj"):
        for i, d in enumerate(decls):
            weaker, n = re.subn(rf"^    \(_?{assumption} : .*\n", "", d, flags=re.M)
            if n != 1:
                raise ValueError("expected one assumption")
            if i < 2 or assumption == "inj":
                header += f"/-- error: unknown identifier '{assumption}' -/\n#guard_msgs in\n"
            header += f"theorem without_{assumption}{i} " + weaker + "\n\n"
    return header + "end Orbit\n" + (HERE / "Audit.lean").read_text()


if __name__ == "__main__":
    print(unit())
