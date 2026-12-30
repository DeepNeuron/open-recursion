"""Optional refresh from a trusted, pinned LeanDuet checkout. No network."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

PIN = "57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c"
SOURCE = Path(__file__).with_name("Panel.lean")


def extract(checkout):
    base = Path(checkout).resolve()
    if subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=base).decode().strip() != PIN:
        raise ValueError("wrong LeanDuet revision")
    if subprocess.check_output(["git", "status", "--porcelain"], cwd=base):
        raise ValueError("expected clean LeanDuet checkout")
    sys.path.insert(0, str(base))
    import server
    from scripts.proof_dependencies import project

    src = SOURCE.read_bytes()
    digest = hashlib.sha256(src).hexdigest()
    cases = [dict(label=n, path=SOURCE.name, declaration="Relay." + n, sha256=digest)
             for n in ("home", "turn", "mirror")]
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / SOURCE.name).write_bytes(src)
        (root / "lean-toolchain").write_text("leanprover/lean4:v4.19.0\n")
        (root / "lakefile.toml").write_text('name = "Lab"\n[[lean_lib]]\nname = "Panel"\n')
        result = server.project_benchmark_evidence(root, cases)
    pairs = result["statementComparisons"]
    if len(pairs) != 3 or not all(p["statementDefEq"] is True for p in pairs):
        raise ValueError("statement comparison failed")
    orders = {}
    for case in result["cases"]:
        graph = project(case["context"])
        if graph["status"] != "projected" or len(graph["interface"]) != 5:
            raise ValueError("unexpected projection")
        bindings = {b["id"]: b["slot"] for b in case["context"]["bindings"]}
        event = next(e for e in graph["events"] if e["id"] == graph["root"])
        ports = sorted(event["inputs"], key=lambda p: p["index"])
        if [p["index"] for p in ports] != [1, 2, 3, 4]:
            raise ValueError("unexpected proof ports")
        order = [bindings[p["producer"]] - 1 for p in ports]
        if sorted(order) != list(range(4)):
            raise ValueError("not a premise permutation")
        orders[case["label"]] = order
    return dict(orders=orders, comparisons=len(pairs), panel_sha256=digest, leanduet=PIN)


if __name__ == "__main__":
    print(json.dumps(extract(sys.argv[1]), indent=2, sort_keys=True))
