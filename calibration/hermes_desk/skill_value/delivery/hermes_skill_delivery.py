#!/usr/bin/env python3
"""Reproduce the skill_view measurement controls for NousResearch/hermes-agent.

Run from a trusted Hermes checkout with its Python dependencies installed:
    python /path/to/hermes_skill_delivery.py
Tested on 281d3248d87732f7cea77866ff619af5b6e7fbb2. No model calls.
Each fixture uses a new subprocess and temporary profile. The repeat case
makes two calls in the same task. JSON lines describe tool returns only.
See issues #82253 (routing) and #96704 (efficacy). These are purpose-built
controls, not a sample for estimating real-world frequencies.
"""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

NAME = "sample-route"
EXPECTED = {
    "active": ["ALPHA"], "revised": ["BETA"], "disabled": ["disabled"],
    "absent": ["not found"], "duplicate": ["ambiguous"],
    "reference": ["reference"], "alias": ["ALPHA"], "repeat": ["ALPHA", "unchanged"],
}


def body(label):
    return (f"---\nname: {NAME}\ndescription: Route a synthetic sample.\n---\n\n"
            f"Return {label} for a striped sample.\n")


def install(home, path, label):
    d = home / "skills" / path
    (d / "references").mkdir(parents=True)
    (d / "SKILL.md").write_text(body(label), encoding="utf-8")
    (d / "references/table.md").write_text("The sample has stripes.", encoding="utf-8")


def classify(result):
    if result.get("success") is False:
        return next((k for k in ("disabled", "not found", "ambiguous")
                     if k in result.get("error", "").lower()), "other error")
    if result.get("success") is not True or result.get("name") != NAME:
        return "unrecognized"
    if result.get("dedup") and result.get("content_returned") is False:
        return "unchanged"
    if result.get("file") == "references/table.md" and result.get("content") == "The sample has stripes.":
        return "reference"
    for label in ("ALPHA", "BETA"):
        if result.get("content") == body(label):
            return label
    return "unexpected content"


def worker(case):
    home = Path(os.environ["HERMES_HOME"])
    home.mkdir()
    config = "skills:\n  disabled: [sample-route]\n" if case == "disabled" else "{}\n"
    (home / "config.yaml").write_text(config, encoding="utf-8")
    if case != "absent":
        install(home, "lab/route-dir", "BETA" if case == "revised" else "ALPHA")
    if case == "duplicate":
        install(home, "other/second-dir", "GAMMA")
    sys.path.insert(0, str(Path.cwd()))
    from tools import skills_tool
    from tools.registry import registry
    if not Path(skills_tool.__file__).samefile("tools/skills_tool.py"):
        raise RuntimeError("Unexpected Hermes module")
    args = {"name": "route-dir" if case == "alias" else NAME}
    if case == "reference":
        args["file_path"] = "references/table.md"
    for n in range(2 if case == "repeat" else 1):
        result = json.loads(registry.dispatch("skill_view", args, task_id="sample-test"))
        content = result.get("content")
        print(json.dumps(dict(case=case, call=n+1, args=args, success=result.get("success"),
                              resolved_name=result.get("name"), path=result.get("path"),
                              observed=classify(result),
                              sha256=hashlib.sha256(content.encode()).hexdigest()
                              if isinstance(content, str) else None)))


def run(case):
    with tempfile.TemporaryDirectory() as root:
        env = {k: os.environ[k] for k in ("PATH", "PYTHONPATH", "LANG", "SYSTEMROOT") if k in os.environ}
        env.update(HOME=root, USERPROFILE=root, HERMES_HOME=str(Path(root) / ".hermes"))
        completed = subprocess.run([sys.executable, str(Path(__file__).resolve()), "--fixture", case],
                                   cwd=Path.cwd(), env=env, stdout=subprocess.PIPE, text=True,
                                   check=True, timeout=90, stdin=subprocess.DEVNULL)
        return [json.loads(line) for line in completed.stdout.splitlines()]


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--fixture":
        worker(sys.argv[2])
    elif len(sys.argv) == 1 and Path("tools/skills_tool.py").is_file():
        with concurrent.futures.ThreadPoolExecutor(max_workers=3) as pool:
            for case, rows in zip(EXPECTED, pool.map(run, EXPECTED)):
                for row in rows:
                    print(json.dumps(row))
                if [r["observed"] for r in rows] != EXPECTED[case]:
                    raise SystemExit(f"Unexpected behavior in {case}")
    else:
        raise SystemExit("Run without arguments from the Hermes checkout root.")
