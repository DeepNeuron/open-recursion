"""Report inputs should be regular files, even in a partial checkout."""
import os
import shutil
import subprocess
import sys

import pytest

from test_validate import REPO, add_result


RESULT = "results/RES-0001.yaml"
TRAIL = ["evidence_trail.py", "RES-0001", "--root", ".", "--format", "json"]


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="requires named pipes")
@pytest.mark.parametrize("args,record", [
    (["artifact_exposure.py", "--root", "."], RESULT),
    (["verify_artifacts.py", RESULT, "--artifact-root", "."], RESULT),
    (["reproduction_checklist.py", "RES-0001", "--root", "."], RESULT),
    (TRAIL, RESULT),
    (TRAIL, "verifications/VER-0001.yaml"),
])
def test_report_rejects_a_named_pipe_without_waiting_for_a_writer(tmp_path, args, record):
    if args[0] == "artifact_exposure.py":
        shutil.copytree(REPO / "schemas", tmp_path / "schemas")
    if record != RESULT:
        add_result(tmp_path)
    path = tmp_path / record
    path.parent.mkdir(exist_ok=True)
    os.mkfifo(path)
    result = subprocess.run(
        [sys.executable, str(REPO / "tools" / args[0]), *args[1:]],
        cwd=tmp_path, capture_output=True, text=True, timeout=10,
    )
    assert result.returncode == 2
    assert not result.stdout and "Traceback" not in result.stderr
    assert record in result.stderr and "regular file" in result.stderr
