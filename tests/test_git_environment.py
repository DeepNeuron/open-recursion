"""Check the environment inherited by pytest before fixtures start."""
import os
import subprocess
import sys

import pytest

from test_validate import REPO, git


def run_deletion_test(**env):
    # Start a fresh session so the settings are present before fixture setup.
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "tests/test_validate.py::test_deleting_a_record_is_detected"],
        cwd=REPO, env={**os.environ, "PYTEST_ADDOPTS": "", **env},
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr


def test_git_fixture_leaves_callers_index_untouched(tmp_path):
    git(tmp_path, "init", "-q", "-b", "caller")
    (tmp_path / "waiting.txt").write_text("Staged in the caller.\n", encoding="utf-8")
    git(tmp_path, "add", "waiting.txt")
    index = tmp_path / ".git/index"
    before = index.read_bytes()

    # A hook can point to an absolute index outside the test checkout.
    run_deletion_test(GIT_INDEX_FILE=str(index))
    assert index.read_bytes() == before


def test_git_fixture_does_not_run_global_hooks(tmp_path):
    marker = tmp_path / "called"
    hook = tmp_path / "pre-commit"
    hook.write_text('#!/bin/sh\necho called >> "$HOOK_MARKER"\n', encoding="utf-8")
    hook.chmod(0o755)
    config = tmp_path / "global"
    git(tmp_path, "config", "--file", str(config), "core.hooksPath", str(tmp_path))
    run_deletion_test(GIT_CONFIG_GLOBAL=str(config), HOOK_MARKER=str(marker))
    assert not marker.exists()


@pytest.mark.parametrize("source", ["template", "xdg"])
def test_git_fixture_stages_records_despite_external_ignores(tmp_path, source):
    # Ignoring the objection in the base commit makes its deletion invisible.
    env = {"GIT_CONFIG_GLOBAL": os.devnull}
    if source == "template":
        env["GIT_TEMPLATE_DIR"] = str(tmp_path)
        ignore = tmp_path / "info/exclude"
    else:
        env["XDG_CONFIG_HOME"] = str(tmp_path)
        ignore = tmp_path / "git/ignore"
    ignore.parent.mkdir()
    ignore.write_text("objections/OBJ-0001.yaml\n", encoding="utf-8")
    run_deletion_test(**env)


def test_git_environment_discovery_ignores_broken_system_config(tmp_path):
    config = tmp_path / "system"
    config.write_text("[unclosed\n", encoding="utf-8")
    run_deletion_test(GIT_CONFIG_NOSYSTEM="0", GIT_CONFIG_SYSTEM=str(config))
