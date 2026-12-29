"""Render the finite skill library through the pinned Hermes registry, in isolation."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from . import protocol as p


def load(checkout):
    def git(*args):
        return subprocess.check_output(["git", "-C", checkout, *args], text=True).strip()
    if git("rev-parse", "HEAD") != p.HERMES or git("status", "--porcelain"):
        raise ValueError("expected clean pinned Hermes checkout")
    with tempfile.TemporaryDirectory() as root:
        env = {k: os.environ[k] for k in ("PATH", "PYTHONPATH", "LANG") if k in os.environ}
        env.update(HOME=root, HERMES_HOME=str(Path(root)/".hermes"))
        run = subprocess.run([sys.executable, "-m", __spec__.name, str(checkout.resolve())],
                             env=env, check=True, capture_output=True, timeout=180, text=True)
        rows = json.loads(run.stdout)
    if rows != p.library():
        raise ValueError("Hermes content mismatch")
    return {body: returned for body, returned in zip(p.library(), rows, strict=True)}


def serve(checkout):
    home = Path(os.environ["HERMES_HOME"])
    home.mkdir()
    (home/"config.yaml").write_text("{}\n")
    sys.path.insert(0, str(checkout))
    from tools import skills_tool
    from tools.registry import registry
    if not Path(skills_tool.__file__).samefile(checkout/"tools"/"skills_tool.py"):
        raise ValueError("module")
    results = []
    for i, body in enumerate(p.library()):
        name = body.splitlines()[1].split()[1]
        path = home / "skills" / name / "SKILL.md"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body, encoding="utf-8")
        obj = json.loads(registry.dispatch("skill_view", {"name": name},
                                           task_id=f"render-{i}"))
        if not (obj.get("success") is True and obj["name"] == name
                and obj["content"] == body and Path(obj["skill_dir"]).samefile(path.parent)):
            raise ValueError(f"unexpected skill return {i}")
        results.append(obj["content"])
    print(json.dumps(results))


if __name__ == "__main__":
    serve(Path(sys.argv[1]))
