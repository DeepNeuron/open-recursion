"""Keep temporary Git histories separate from the caller's repository and settings."""
import os
import shutil
import subprocess

import pytest


@pytest.fixture(scope="session")
def git_settings(tmp_path_factory):
    # Git also reads per-user ignore and attribute files by default, even
    # with an empty global config. Leave HOME and XDG alone for other tools.
    config = tmp_path_factory.mktemp("git-settings") / "config"
    config.write_text(
        f"[core]\n\texcludesFile = {os.devnull}\n\tattributesFile = {os.devnull}\n",
        encoding="utf-8",
    )
    return {
        "GIT_CONFIG_GLOBAL": str(config),
        "GIT_CONFIG_NOSYSTEM": "1",
        "GIT_ATTR_NOSYSTEM": "1",
        "GIT_TEMPLATE_DIR": "",  # Do not copy the caller's hooks into git init.
    }


@pytest.fixture(scope="session")
def git_local_variables(git_settings):
    if not shutil.which("git"):
        return ()
    return subprocess.check_output(
        ["git", "rev-parse", "--local-env-vars"], text=True, env={**os.environ, **git_settings},
    ).splitlines()


@pytest.fixture(autouse=True)
def isolate_git(monkeypatch, git_local_variables, git_settings):
    # A hook can export GIT_INDEX_FILE or GIT_DIR. Even git -C <tmp>
    # would then write to the caller. Tests can still set their own values.
    for name in git_local_variables:
        monkeypatch.delenv(name, raising=False)
    # A hook may name an attribute source that exists only in the caller.
    monkeypatch.delenv("GIT_ATTR_SOURCE", raising=False)
    # --local-env-vars omits commit metadata inherited by hooks. Git uses
    # those names and emails even when the test helper sets its own with -c.
    for role in ("AUTHOR", "COMMITTER"):
        for field in ("NAME", "EMAIL", "DATE"):
            monkeypatch.delenv(f"GIT_{role}_{field}", raising=False)
    for name, value in git_settings.items():
        monkeypatch.setenv(name, value)
