"""Public calibration examples depend on the exact bytes in Git."""
import shutil

from test_validate import REPO, git


def test_checkout_preserves_calibration_inputs(tmp_path):
    # Exercise checkout conversion even on a host that normally uses LF.
    source = REPO / "calibration"
    paths = (
        "paired-review/example/key.json",
        "paired-review/example/grades.json",
        "epistemic_observatory/demo_fixtures/investigation.json",
    )
    git(tmp_path, "init", "-q")
    if (source / ".gitattributes").exists():
        shutil.copyfile(source / ".gitattributes", tmp_path / ".gitattributes")
    for path in paths:
        (tmp_path / path).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source / path, tmp_path / path)

    git(tmp_path, "-c", "core.autocrlf=false", "add", "--", *paths)
    for path in paths:
        (tmp_path / path).unlink()
    git(tmp_path, "-c", "core.autocrlf=true", "checkout-index", "--all")
    for path in paths:
        assert (tmp_path / path).read_bytes() == (source / path).read_bytes(), path
