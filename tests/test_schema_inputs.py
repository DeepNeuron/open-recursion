"""A broken schema is a tool input error, not a finding against a record."""
import os
import subprocess
import sys

import pytest

from test_validate import add_result, repo  # noqa: F401


def run(repo, tool, *args):
    return subprocess.run(
        [sys.executable, str(repo / "tools" / tool), *args],
        cwd=repo, capture_output=True, text=True,
    )


@pytest.mark.parametrize("kind,content,detail", [
    ("common", "{}", "$defs"),
    ("common", "$defs: []", "$defs"),
    ("result", "", "mapping"),
    ("result", "$defs: []", "$defs"),
    ("result", "type: invalid", "invalid"),
    ("result", "type: [", "YAML"),
    ("authority", None, "missing"),
])
def test_validator_names_the_unusable_schema(repo, kind, content, detail):
    path = repo / "schemas" / f"{kind}.schema.yaml"
    if content is None:
        path.rename(path.with_suffix(".bak"))
    else:
        path.write_text(content, encoding="utf-8")
    proc = run(repo, "validate.py")
    assert proc.returncode == 1 and proc.stdout == ""
    assert "Traceback" not in proc.stderr
    assert path.name in proc.stderr and detail in proc.stderr


@pytest.mark.parametrize("content", [None, '$ref: "#/$defs/absent"'])
@pytest.mark.parametrize("tool,args", [
    ("validate.py", []),
    ("artifact_exposure.py", []),
    ("evidence_trail.py", ["RES-0001", "--format", "json"]),
    pytest.param("verify_artifacts.py", ["results/RES-0001.yaml", "--artifact-root", "."],
                 marks=pytest.mark.skipif(os.name != "posix", reason="POSIX file descriptors")),
])
def test_missing_result_schema_or_definition_never_produces_a_report(repo, tool, args, content):
    add_result(repo)
    path = repo / "schemas/result.schema.yaml"
    if content is None:
        path.rename(path.with_suffix(".bak"))
    else:
        path.write_text(content, encoding="utf-8")
    proc = run(repo, tool, *args)
    assert proc.returncode == (1 if tool == "validate.py" else 2)
    assert proc.stdout == "" and "Traceback" not in proc.stderr
    assert path.name in proc.stderr
    if content:
        assert "absent" in proc.stderr
