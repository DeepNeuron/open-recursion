import subprocess
import sys

import pytest

from test_validate import REPO, git, write


def commit(root, path, title):
    write(root, path, {"id": path.stem, "title": title})
    git(root, "add", str(path))
    git(root, "commit", "-qm", title)


@pytest.fixture
def history(tmp_path):
    git(tmp_path, "init", "-q", "-b", "main")
    commit(tmp_path, tmp_path / "decisions/ADR-0001.yaml", "Existing decision")
    return tmp_path


def check(root, *refs):
    return subprocess.run(
        [sys.executable, str(REPO / "tools/check_record_ids.py"), "--base", "main", *refs],
        cwd=root, capture_output=True, text=True,
    )


def test_competing_proposals_group_shared_versions_and_leave_checkout_alone(history):
    path = history / "decisions/ADR-0002.yaml"
    git(history, "checkout", "-qb", "one")
    commit(history, path, "First proposal")
    git(history, "checkout", "-qb", "shared")
    commit(history, history / "questions/GQ-0001.yaml", "Follow-up")
    git(history, "checkout", "-qb", "two", "main")
    commit(history, path, "Different proposal")
    path.write_text("local edit", encoding="utf-8")

    result = check(history, "two", "one", "shared")
    assert result.returncode == 0, result.stderr
    assert "collisions: 1" in result.stdout
    assert result.stdout.count("decisions/ADR-0002.yaml") == 2
    assert "one, shared" in result.stdout
    assert "two" in result.stdout
    assert path.read_text(encoding="utf-8") == "local edit"
    assert "collisions: 0" in check(history, "one", "shared").stdout


def test_base_claim_after_fork_is_reported(history):
    path = history / "questions/GQ-0001.yaml"
    git(history, "checkout", "-qb", "proposal")
    commit(history, path, "Proposed question")
    git(history, "checkout", "-q", "main")
    commit(history, path, "Question already on main")

    result = check(history, "proposal")
    assert result.returncode == 0, result.stderr
    assert "GQ-0001" in result.stdout
    assert "main" in result.stdout and "proposal" in result.stdout


def test_edits_and_unrelated_yaml_do_not_claim_new_ids(history):
    for branch in ("one", "two"):
        git(history, "checkout", "-qb", branch, "main")
        commit(history, history / "decisions/ADR-0001.yaml", branch)
        commit(history, history / "docs/example.yaml", branch)

    result = check(history, "one", "two")
    assert result.returncode == 0, result.stderr
    assert "collisions: 0" in result.stdout


def test_unknown_ref_is_an_incomplete_scan(history):
    result = check(history, "main", "unfetched")
    assert result.returncode == 2
    assert "unfetched" in result.stderr
    assert not result.stdout


def test_local_branch_does_not_hide_fetched_proposal(history):
    path = history / "decisions/ADR-0002.yaml"
    git(history, "branch", "pr/3")
    git(history, "checkout", "-qb", "one")
    commit(history, path, "First proposal")
    git(history, "update-ref", "refs/remotes/pr/3", "HEAD")
    git(history, "checkout", "-qb", "two", "main")
    commit(history, path, "Second proposal")
    git(history, "config", "core.warnAmbiguousRefs", "false")

    ambiguous = check(history, "pr/3", "two")
    assert ambiguous.returncode == 2
    assert not ambiguous.stdout
    assert "pr/3" in ambiguous.stderr and "full ref" in ambiguous.stderr

    fetched = check(history, "refs/remotes/pr/3", "two")
    assert fetched.returncode == 0, fetched.stderr
    assert "ADR-0002" in fetched.stdout
    assert "collisions: 0" in check(history, "refs/heads/pr/3", "two").stdout


def test_local_replacement_cannot_hide_a_record_id_collision(history):
    for branch in ("one", "two"):
        git(history, "checkout", "-qb", branch, "main")
        commit(history, history / "decisions/ADR-0002.yaml", branch)
    git(history, "replace", "one", "two")

    result = check(history, "one", "two")
    assert result.returncode == 0, result.stderr
    assert "collisions: 1" in result.stdout
    assert result.stdout.count("decisions/ADR-0002.yaml") == 2


def test_tag_cannot_silently_replace_target_branch(history):
    git(history, "tag", "main")
    result = check(history, "HEAD")
    assert result.returncode == 2
    assert "main" in result.stderr and "full ref" in result.stderr
    assert not result.stdout


def test_conflicting_base_options_are_incomplete_comparisons(history):
    git(history, "branch", "other")
    result = check(history, "--base=other", "HEAD")
    assert result.returncode == 2
    assert "conflicting --base" in result.stderr
    assert not result.stdout
    assert check(history, "--base=main", "HEAD").returncode == 0
