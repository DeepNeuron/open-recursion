"""Check the distributable plugin in isolation from the source skills."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest
import yaml


ROOT = Path(__file__).resolve().parents[1]
MARKET = Path(".github/plugin/marketplace.json")
PLUGIN = Path("plugins/evidence-audit")
NAMES = {"claim-audit", "independent-review"}
PACKAGE = "evidence-audit@open-recursion"


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def test_marketplace_points_to_the_versioned_plugin():
    market = read_json(ROOT / MARKET)
    manifest = read_json(ROOT / PLUGIN / "plugin.json")
    assert market["name"] == "open-recursion"
    entry, = [p for p in market["plugins"] if p["name"] == PLUGIN.name]
    assert entry["source"] == f"./{PLUGIN.as_posix()}"
    assert manifest["$schema"] == "https://agent-plugins.org/schemas/1.0.0/plugin.schema.json"
    assert manifest["name"] == entry["name"]
    assert manifest["version"] == entry["version"]
    assert manifest["description"] == entry["description"]
    assert manifest["license"] == "Apache-2.0"
    assert (ROOT / PLUGIN / "LICENSE").read_bytes() == (ROOT / "LICENSE").read_bytes()


def files(root):
    for path in root.rglob("*"):
        assert not path.is_symlink(), path
        if path.is_file() and "__pycache__" not in path.parts:
            yield path.relative_to(root)


def test_bundle_matches_both_standalone_skills():
    bundle = ROOT / PLUGIN
    expected = {Path(name) for name in ("README.md", "LICENSE", "plugin.json")}
    for name in NAMES:
        skill = Path("skills") / name
        for path in files(ROOT / skill):
            expected.add(skill / path)
            assert (bundle / skill / path).read_bytes() == (ROOT / skill / path).read_bytes(), path
        start, header, body = (bundle / skill / "SKILL.md").read_text(encoding="utf-8").split("---", 2)
        metadata = yaml.safe_load(header)
        assert not start and body.strip()
        assert metadata["name"] == name
        assert metadata["description"].strip()
        assert metadata["license"] == "Apache-2.0"
    assert set(files(bundle)) == expected


@pytest.fixture
def checkout(tmp_path):
    # No parent skills/, repository tools or Git metadata available to the plugin.
    root = tmp_path / "local marketplace"
    (root / MARKET).parent.mkdir(parents=True)
    shutil.copyfile(ROOT / MARKET, root / MARKET)
    shutil.copytree(ROOT / PLUGIN, root / PLUGIN, symlinks=True)
    return root


def test_packaged_examples_run_without_a_repository(checkout):
    def run(path, *args, data=None):
        return json.loads(subprocess.check_output(
            [sys.executable, "-I", path, *args], cwd=checkout / PLUGIN, text=True,
            input=json.dumps(data) if data is not None else None,
        ))

    review = "skills/independent-review"
    trail = run(f"{review}/scripts/overlap.py", f"{review}/examples/shared-run.json")
    assert trail["repeated_references"] == [{"field": "ci_run", "records": ["VER-0001", "VER-0002"]}]
    assert trail["without_log_or_run"] == ["VER-0003"]

    example = f"{review}/examples/shared_fixture.py"
    graph = run(f"{review}/scripts/topology.py", data=run(example, "pair"))
    assert graph["shared_declared_sources"] == [{"kind": "artifact", "ref": "completed-only/v1"}]
    rows = run("skills/claim-audit/scripts/check_rates.py", data=run(example, "rates"))
    assert [(r["id"], r["arithmetic"], r["bounds"]) for r in rows] == [
        (f"run-{run_id}/{case}", verdict, bounds)
        for run_id in ("A", "B")
        for case, verdict, bounds in [
            ("export", "match", ["20", "20"]),
            ("plan", "mismatch", ["0", "0"]),
            ("unknown", "unresolved", ["0", "20"]),
        ]
    ]


@pytest.mark.skipif(not shutil.which("copilot"), reason="requires GitHub Copilot CLI")
def test_copilot_install_and_uninstall(checkout, tmp_path):
    # Keep the real CLI away from the user's configuration and workspace.
    home = tmp_path / "home"
    home.mkdir()
    env = {"HOME": str(home), "COPILOT_HOME": str(home / ".copilot"),
           "PATH": os.environ["PATH"], "CI": "1", "NO_COLOR": "1"}

    def cli(*args):
        return subprocess.check_output(
            ["copilot", *args], cwd=home, env=env, text=True, timeout=60,
        )

    def skills():
        return [s for s in json.loads(cli("skill", "list", "--json")) if s["source"] == "plugin"]

    assert not skills()
    cli("plugin", "marketplace", "add", str(checkout))
    cli("plugin", "install", PACKAGE)
    plugins = json.loads(cli("plugin", "list", "--json"))
    plugin, = [p for p in plugins if p["marketplace"] == "open-recursion"]
    assert plugin["enabled"] and plugin["name"] == PLUGIN.name
    assert plugin["version"] == read_json(checkout / PLUGIN / "plugin.json")["version"]
    installed = skills()
    assert sorted(s["name"] for s in installed) == sorted(NAMES)
    assert all(s["enabled"] for s in installed)
    cli("plugin", "uninstall", PACKAGE)
    assert not any(s["enabled"] for s in skills())
