"""Keep temporary Git histories separate from the caller's repository."""
import shutil
import subprocess

import pytest


@pytest.fixture(scope="session")
def git_local_variables():
    if not shutil.which("git"):
        return ()
    return subprocess.check_output(["git", "rev-parse", "--local-env-vars"], text=True).splitlines()


@pytest.fixture(autouse=True)
def isolate_git(monkeypatch, git_local_variables):
    # A hook can export GIT_INDEX_FILE or GIT_DIR. Even git -C <tmp>
    # would then write to the caller. Tests can still set their own values.
    for name in git_local_variables:
        monkeypatch.delenv(name, raising=False)
