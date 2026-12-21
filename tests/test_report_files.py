"""Report inputs should be regular files, even in a partial checkout."""
import os
import shutil
import subprocess
import sys
from pathlib import Path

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
        # Exercise the result reader even if the checkout has unrelated local files.
        schemas = tmp_path / "schemas"
        schemas.mkdir()
        for name in ("common.schema.yaml", "result.schema.yaml"):
            shutil.copy2(REPO / "schemas" / name, schemas / name)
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


@pytest.mark.skipif(not hasattr(os, "mkfifo"), reason="requires named pipes")
@pytest.mark.parametrize("via_link", [False, True])
def test_shared_yaml_reader_checks_file_type_before_opening(tmp_path, via_link, monkeypatch):
    from validate import load_yaml

    pipe = tmp_path / "queue.yaml"
    os.mkfifo(pipe)
    path = pipe
    if via_link:
        path = tmp_path / "alias.yaml"
        path.symlink_to(pipe)

    def unexpected_open(*args, **kwargs):
        pytest.fail("opening the pipe would wait for a writer")

    monkeypatch.setattr(Path, "open", unexpected_open)
    with pytest.raises(OSError, match="regular file") as error:
        load_yaml(path)
    assert error.value.filename == str(path)


def test_shared_yaml_reader_preserves_missing_paths_and_regular_links(tmp_path):
    from validate import load_yaml

    path = tmp_path / "record.yaml"
    with pytest.raises(FileNotFoundError):
        load_yaml(path)
    path.write_text("n: 1\n", encoding="utf-8")
    alias = tmp_path / "alias.yaml"
    try:
        alias.symlink_to(path)
    except (NotImplementedError, OSError) as exc:
        pytest.skip(f"symlink creation unavailable: {exc}")
    assert load_yaml(alias) == load_yaml(path) == {"n": 1}
