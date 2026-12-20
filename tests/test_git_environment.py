"""Check the environment inherited by pytest before fixtures start."""
import os
import subprocess
import sys

from test_validate import REPO, git


def test_git_fixture_leaves_callers_index_untouched(tmp_path):
    git(tmp_path, "init", "-q", "-b", "caller")
    (tmp_path / "waiting.txt").write_text("Staged in the caller.\n", encoding="utf-8")
    git(tmp_path, "add", "waiting.txt")
    index = tmp_path / ".git/index"
    before = index.read_bytes()

    # Start pytest as a hook would, with an absolute index outside the
    # test checkout. The deletion test stages a complete synthetic tree.
    proc = subprocess.run(
        [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider",
         "tests/test_validate.py::test_deleting_a_record_is_detected"],
        cwd=REPO, env={**os.environ, "GIT_INDEX_FILE": str(index), "PYTEST_ADDOPTS": ""},
        capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stdout + proc.stderr
    assert index.read_bytes() == before
