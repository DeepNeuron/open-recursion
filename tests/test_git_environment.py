"""Check the environment inherited by pytest before fixtures start."""
import os
import subprocess
import sys

import pytest

from test_validate import REPO, git


def run_deletion_test(tmp_path, **env):
    # Start a fresh session so the settings are present before fixture setup.
    # Give the child its own base so concurrent sessions never race to
    # clean up a shared pytest-current link.
    work = tmp_path / "pytest"
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", "--basetemp", str(work),
         "tests/test_validate.py::test_deleting_a_record_is_detected"],
        cwd=REPO, env={**os.environ, "PYTEST_ADDOPTS": "", **env},
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    return work


def test_git_fixture_leaves_callers_index_untouched(tmp_path):
    git(tmp_path, "init", "-q", "-b", "caller")
    (tmp_path / "waiting.txt").write_text("Staged in the caller.\n", encoding="utf-8")
    git(tmp_path, "add", "waiting.txt")
    index = tmp_path / ".git/index"
    before = index.read_bytes()

    # A hook can point to an absolute index outside the test checkout.
    run_deletion_test(tmp_path, GIT_INDEX_FILE=str(index))
    assert index.read_bytes() == before


def test_git_fixture_commits_use_the_test_identity(tmp_path):
    # A pre-commit hook can inherit the pending commit's author and date.
    work = run_deletion_test(
        tmp_path,
        GIT_AUTHOR_NAME="Outer Author", GIT_AUTHOR_EMAIL="author@example.invalid",
        GIT_COMMITTER_NAME="Outer Committer", GIT_COMMITTER_EMAIL="committer@example.invalid",
        GIT_AUTHOR_DATE="@946782245 +0000", GIT_COMMITTER_DATE="@978334200 +0000",
    )
    # Pytest can also create a "current" link to the same test directory.
    repo, = {path.parent.resolve() for path in work.glob("*/repo/.git")}
    commits = subprocess.check_output(
        ["git", "log", "--format=%an|%ae|%cn|%ce|%at|%ct"], cwd=repo, text=True,
    ).splitlines()
    assert commits
    for commit in commits:
        *identity, authored, committed = commit.split("|")
        assert identity == ["t", "t@example.com", "t", "t@example.com"]
        assert authored != "946782245" and committed != "978334200"


def test_git_fixture_does_not_inherit_the_callers_attribute_source(tmp_path):
    # git --attr-source=HEAD passes this setting to hooks. The temporary
    # repository has no HEAD when the deletion test stages its first files.
    run_deletion_test(tmp_path, GIT_ATTR_SOURCE="HEAD")


def test_git_fixture_does_not_run_global_hooks(tmp_path):
    marker = tmp_path / "called"
    hook = tmp_path / "pre-commit"
    hook.write_text('#!/bin/sh\necho called >> "$HOOK_MARKER"\n', encoding="utf-8")
    hook.chmod(0o755)
    config = tmp_path / "global"
    git(tmp_path, "config", "--file", str(config), "core.hooksPath", str(tmp_path))
    run_deletion_test(tmp_path, GIT_CONFIG_GLOBAL=str(config), HOOK_MARKER=str(marker))
    assert not marker.exists()


@pytest.mark.parametrize("source", ["template", "xdg"])
def test_git_fixture_stages_records_despite_external_ignores(tmp_path, source):
    # Ignoring the objection in the base commit makes its deletion invisible.
    env = {"GIT_CONFIG_GLOBAL": os.devnull}
    if source == "template":
        template = tmp_path / "template"
        env["GIT_TEMPLATE_DIR"] = str(template)
        ignore = template / "info/exclude"
    else:
        env["XDG_CONFIG_HOME"] = str(tmp_path)
        ignore = tmp_path / "git/ignore"
    ignore.parent.mkdir(parents=True)
    ignore.write_text("objections/OBJ-0001.yaml\n", encoding="utf-8")
    run_deletion_test(tmp_path, **env)


def test_git_environment_discovery_ignores_broken_system_config(tmp_path):
    config = tmp_path / "system"
    config.write_text("[unclosed\n", encoding="utf-8")
    run_deletion_test(tmp_path, GIT_CONFIG_NOSYSTEM="0", GIT_CONFIG_SYSTEM=str(config))
