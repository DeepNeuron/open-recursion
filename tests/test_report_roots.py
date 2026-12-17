"""An empty shell variable must not select the current working directory."""
import hashlib
import os
import subprocess
import sys

import pytest

from test_validate import REPO, add_result, edit, repo  # noqa: F401


@pytest.mark.parametrize("tool,args", [
    ("artifact_exposure.py", ["--root"]),
    ("evidence_trail.py", ["RES-0001", "--format", "json", "--root"]),
    pytest.param("verify_artifacts.py", ["results/RES-0001.yaml", "--artifact-root"],
                 marks=pytest.mark.skipif(os.name != "posix", reason="POSIX file descriptors")),
])
def test_empty_report_root_does_not_select_the_working_directory(repo, tool, args):
    add_result(repo)
    data = b"matching local artifact"
    (repo / "out.csv").write_bytes(data)
    edit(repo, "results/RES-0001.yaml", lambda r: r["reproduction"]["artifacts"][0].update(
        sha256=hashlib.sha256(data).hexdigest(),
    ))

    def run(root):
        return subprocess.run(
            [sys.executable, str(REPO / "tools" / tool), *args, root],
            cwd=repo, capture_output=True, text=True,
        )

    explicit = run(".")
    assert explicit.returncode == 0, explicit.stderr
    assert explicit.stdout
    empty = run("")
    assert empty.returncode == 2
    assert empty.stdout == ""
    assert args[-1] in empty.stderr and "nonempty" in empty.stderr
