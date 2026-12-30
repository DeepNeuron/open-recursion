"""Optional proof dependency check, reusing the ANABASIS-003 LeanDuet adapter."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import tempfile

PIN = "57a12bc089aaace8b6b1cd2bc8a195f42cb4e44c"
SOURCE = Path(__file__).with_name("Reflection.lean")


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
    cases = [dict(label=n, path=SOURCE.name, declaration="JointDiscovery." + n, sha256=digest)
             for n in ("viaData", "viaSpec")]
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / SOURCE.name).write_bytes(src)
        (root / "lean-toolchain").write_text("leanprover/lean4:v4.19.0\n")
        (root / "lakefile.toml").write_text('name = "Lab"\n[[lean_lib]]\nname = "Reflection"\n')
        result = server.project_benchmark_evidence(root, cases)
    pairs = result["statementComparisons"]
    if len(pairs) != 1 or not all(p["statementDefEq"] is True for p in pairs):
        raise ValueError("statement comparison failed")
    slots = {}
    for case in result["cases"]:
        graph = project(case["context"])
        if graph["status"] != "projected":
            raise ValueError("missing proof projection")
        slots[case["label"]] = sorted(a["slot"] for a in graph["assumptions"]
                                      if a["occursInBody"])
    return dict(slots=slots, comparisons=len(pairs), source_sha256=digest, leanduet=PIN)


if __name__ == "__main__":
    print(json.dumps(extract(sys.argv[1]), indent=2, sort_keys=True))
