"""Evaluator only. Do not import in the dictionary solver."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

PIN = "57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c"
SOURCE = Path(__file__).with_name("Routes.lean")


def matrix():
    # Nine isolated applications, no alternate premises in scope.
    outcomes = []
    for x, y in product("PQR", repeat=2):
        binders = " ".join(sorted({x, y}))
        src = f"example ({binders} G : Prop) (x : {x}) (f : {y} → G) : G := f x\n"
        p = subprocess.run(["lean", "--stdin", "--json"], input=src,
                           capture_output=True, text=True, check=False)
        messages = [json.loads(line) for line in p.stdout.splitlines() if line]
        if p.stderr or (p.returncode, len(messages)) not in ((0, 0), (1, 1)):
            raise ValueError((p.stderr, messages))
        if messages and (messages[0]["severity"] != "error" or
                         "application type mismatch" not in messages[0]["data"].lower()):
            raise ValueError(messages)
        outcomes.append(p.returncode == 0)
    if outcomes != [i == j for i, j in product(range(3), repeat=2)]:
        raise ValueError(outcomes)
    return outcomes


def extract(base):
    base = Path(base).resolve()
    if (subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=base).decode().strip() != PIN
            or subprocess.check_output(["git", "status", "--porcelain"], cwd=base)):
        raise ValueError("expected clean pinned LeanDuet checkout")
    sys.path.insert(0, str(base))
    import server
    from scripts.proof_dependencies import project

    src = SOURCE.read_bytes()
    digest = sha256(src).hexdigest()
    cases = [dict(label=n, path=SOURCE.name, declaration="Mutual." + n, sha256=digest)
             for n in ("alpha", "beta", "gamma")]
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / SOURCE.name).write_bytes(src)
        (root / "lean-toolchain").write_text("leanprover/lean4:v4.19.0\n")
        (root / "lakefile.toml").write_text('name = "Lab"\n[[lean_lib]]\nname = "Routes"\n')
        result = server.project_benchmark_evidence(root, cases)
    pairs = result["statementComparisons"]
    if len(pairs) != 3 or not all(p["statementDefEq"] is True for p in pairs):
        raise ValueError("statement comparison failed")
    slots = {}
    for case in result["cases"]:
        graph = project(case["context"])
        if graph["status"] != "projected":
            raise ValueError("missing proof projection")
        slots[case["label"]] = sorted(a["slot"] for a in graph["assumptions"]
                                      if a["occursInBody"])
    return dict(slots=slots, comparisons=len(pairs), routes_sha256=digest, leanduet=PIN)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        print("typed applications:", matrix())
    else:
        print(json.dumps(extract(sys.argv[1]), indent=2, sort_keys=True))
