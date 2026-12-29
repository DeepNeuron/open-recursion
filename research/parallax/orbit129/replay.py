"""Pinned local LeanDuet adapter. Print only aggregate counts. Run on trusted code."""

import hashlib
import json
import subprocess
import sys
import tempfile
from pathlib import Path

from measure import BASE, NAMED, ROOT, check_sources, measure, require, spans


def pinned(path, digest):
    data = path.read_bytes()
    require(hashlib.sha256(data).hexdigest() == digest, f"unexpected revision of {path.name}")
    return data.decode()


def compile_pair(ld, semantic, base, named):
    header = base.split("namespace Orbit")[0]
    require(named.startswith(header), "different imports")
    adapter = (ld / "lean/InfoTreeTrace.lean").read_text()
    bundle = header + "import Lean\n" + adapter + "\n"
    offsets = []
    for src, anchor in [(base, "/-- Every pivot"), (named, "theorem pivotNamed ")]:
        cut = src.index(anchor)
        wrapper = "#duet_trace "
        offsets.append((len(header.encode()), len(bundle.encode()) - len(header.encode()),
                        len(src[:cut].encode()), len(wrapper.encode())))
        bundle += src[len(header):cut] + wrapper + src[cut:] + "\n"
    bundle += "\n".join(line for line in (ROOT / "Audit.lean").read_text().splitlines()
                        if not line.startswith("import ")) + "\n"
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp) / "OrbitControl.lean"
        path.write_text(bundle)
        job = subprocess.run(["lean", "-j1", "-DElab.async=false", "-DwarningAsError=true",
                              str(path)], capture_output=True, text=True)
    marker = "LEANDUET_TRACE_JSON:"
    lines = (job.stdout + "\n" + job.stderr).splitlines()
    if job.returncode:
        raise RuntimeError("\n".join(line for line in lines if marker not in line)[:2000])
    for name in ("Orbit.pivot", "Orbit.pivotNamed"):
        require(f"'{name}' depends on axioms: [propext, Classical.choice, Quot.sound]" in lines,
                "unexpected axioms")
    require("ORBIT129 types match and the control does not call the baseline" in lines,
            "missing type check")
    traces = [json.loads(line.split(marker, 1)[1]) for line in lines if marker in line]
    require(len(traces) == 2, "missing or ambiguous trace")
    for trace, src, delta in zip(traces, [base, named], offsets, strict=True):
        semantic._remap_project_trace_ranges(trace, src, *delta)
        trace["tactics"] = semantic._coalesce_trace_observations(trace["tactics"])
    return traces


def main(ld):
    require("version 4.19.0," in subprocess.check_output(["lean", "--version"], text=True),
            "Lean 4.19.0 required")
    base = pinned(BASE, "b40554471f2a1e0ed214ff8c3d09e9dfb7210e37fc787b5e5ec70fc27f1f3277")
    named = pinned(NAMED, "bfe40c403ab1360ff519bd57a7602d51f8295f93e1fa372d2f43c77be77b5a8f")
    check_sources(base, named)
    pinned(ld / "semantic.py", "b7a425d9bad19525f15ddc664b0567b51cf7c7ffe39d127beecbfe070e99fa0b")
    pinned(ld / "scripts/fidelity_alignment.py", "8364d75d9196db2e4d940c4004c884f4d9852582a6d028d296e5abf2f86b4e2d")
    pinned(ld / "lean/InfoTreeTrace.lean", "a35d8bff4b6a412bd742839fb04b3f1846bd15eee254c0c51d3dda5df74c67b2")
    sys.path.insert(0, str(ld))
    import semantic
    from scripts.fidelity_alignment import align_steps
    require(Path(semantic.__file__).resolve() == ld / "semantic.py"
            and Path(align_steps.__code__.co_filename).resolve() == ld / "scripts/fidelity_alignment.py",
            "unexpected adapter module")
    a, b = compile_pair(ld, semantic, base, named)
    result = {
        "calc": measure(base, "Orbit.pivot", a, spans(base, False), align_steps),
        "named": measure(named, "Orbit.pivotNamed", b, spans(named, True), align_steps),
    }
    print(json.dumps(result, sort_keys=True))
    require(result == json.loads((ROOT / "aggregate.json").read_text()), "trace result changed")


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve())
