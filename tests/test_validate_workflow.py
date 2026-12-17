"""Run the validation step against temporary Git histories, without a runner."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

from test_validate import REPO, git, prov, repo, write  # noqa: F401

pytestmark = pytest.mark.skipif(not shutil.which("bash"), reason="workflow uses Bash")


def step(repo, *, before="", created=False, event="push"):
    workflow = yaml.safe_load((REPO / ".github/workflows/validate.yml").read_text(encoding="utf-8"))
    steps = workflow["jobs"]["validate"]["steps"]
    validate = next(s for s in steps if s.get("name") == "Validate records")
    values = {
        "${{ github.event_name }}": event,
        "${{ github.base_ref }}": "main" if event == "pull_request" else "",
        "${{ github.event.before }}": before,
        "${{ github.event.created }}": str(created).lower(),
    }
    env = {name: values[value] for name, value in validate["env"].items()}
    # Use the same Python environment as pytest even outside an activated venv.
    env["PATH"] = str(Path(sys.executable).parent) + os.pathsep + os.environ["PATH"]
    return subprocess.run(
        ["bash", "-e", "-c", validate["run"]], cwd=repo,
        env={**os.environ, **env}, capture_output=True, text=True,
    )


def head(repo):
    return subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()


@pytest.fixture
def initial(repo):
    write(repo, "questions/GQ-9999.yaml", {
        "id": "GQ-9999", "class": "open-question", "title": "Test question",
        "statement": "Synthetic record", "raised_by": "claude", "status": "open",
        "provenance": prov("claude"),
    })
    git(repo, "init", "-q", "-b", "main")
    git(repo, "add", "-A")
    git(repo, "commit", "-qm", "Initial records")
    return head(repo)


@pytest.mark.parametrize("event", ["push", "pull_request"])
def test_workflow_checks_deletions_before_the_last_commit(repo, initial, event):
    git(repo, "update-ref", "refs/remotes/origin/main", initial)
    git(repo, "rm", "questions/GQ-9999.yaml")
    git(repo, "commit", "-qm", "Remove a question")
    git(repo, "commit", "--allow-empty", "-qm", "Unrelated change")
    proc = step(repo, event=event, before=initial if event == "push" else "")
    assert proc.returncode == 1
    assert "[APPEND] questions/GQ-9999.yaml" in proc.stdout, proc.stderr


def test_push_cannot_substitute_last_parent_for_missing_history(repo, initial):
    git(repo, "commit", "--allow-empty", "-qm", "Unrelated change")
    proc = step(repo, before="a" * 40)
    assert proc.returncode != 0
    assert "Cannot verify append-only records" in proc.stdout and "OK:" not in proc.stdout


def test_rewinding_main_cannot_report_a_clean_comparison(repo, initial):
    git(repo, "commit", "--allow-empty", "-qm", "Previous tip")
    before = head(repo)
    git(repo, "checkout", "-q", "--detach", initial)
    proc = step(repo, before=before)
    assert proc.returncode != 0
    assert "Cannot verify append-only records" in proc.stdout and "OK:" not in proc.stdout


def test_first_push_and_clean_update(repo, initial):
    first = step(repo, created=True, before="0" * 40)
    assert first.returncode == 0 and "append-only check skipped" in first.stdout, first.stderr
    git(repo, "commit", "--allow-empty", "-qm", "One")
    git(repo, "commit", "--allow-empty", "-qm", "Two")
    update = step(repo, before=initial)
    assert update.returncode == 0 and "skipped" not in update.stdout, update.stderr
