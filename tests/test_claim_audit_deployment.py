"""Exercise the deployment adapters without a cloud account or web server."""
from html.parser import HTMLParser
import importlib.util
import io
import json
from pathlib import Path
import sys

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
DEPLOY = ROOT / "deploy" / "claim-audit"


def load_module(path):
    spec = importlib.util.spec_from_file_location(path.stem, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def release(tmp_path_factory):
    out = tmp_path_factory.mktemp("build") / "release"
    load_module(DEPLOY / "build.py").build(out)
    return out


def test_space(release):
    root = release / "space"
    card = yaml.safe_load((root / "README.md").read_text().split("---")[1])
    assert card["sdk"] == "static" and card["app_file"] == "index.html"
    assert not list(root.rglob("*.py"))
    assert not (root / "parallax" / "live").exists()

    class Links(HTMLParser):
        def handle_starttag(self, tag, attrs):
            for key, value in attrs:
                if key in ("href", "src") and not value.startswith(("#", "https://")):
                    assert (page.parent / value).is_file(), value

    for page in root.rglob("*.html"):
        Links().feed(page.read_text())


def test_rates_and_sql(release, monkeypatch):
    cloud = release / "cloud-run"
    monkeypatch.syspath_prepend(str(cloud))
    monkeypatch.delitem(sys.modules, "check_rates", raising=False)
    service = load_module(cloud / "service.py")
    assert Path(service.check_rates.__file__).parent == cloud

    def request(path, body, status=200):
        env = dict(PATH_INFO=path, REQUEST_METHOD="POST", CONTENT_TYPE="application/json",
                   CONTENT_LENGTH=str(len(body)), **{"wsgi.input": io.BytesIO(body)})
        codes = []
        result = service.app(env, lambda code, headers: codes.append(int(code[:3])))
        assert codes == [status]
        return json.loads(b"".join(result))

    raw = (release / "rates.json").read_bytes()
    rows = json.loads(raw)
    expected = service.check_rates.audit(raw)
    assert request("/v1/rates", raw) == expected
    assert expected[1]["bounds"] == ["12", "12"]
    assert "SERVICE_URL/bigquery-v1" in (release / "bigquery.sql").read_text()
    calls = [[json.dumps(row)] for row in rows] + [[None]]
    replies = request("/bigquery-v1", json.dumps({"calls": calls}).encode())["replies"]
    assert [json.loads(x) if x is not None else None for x in replies] == expected + [None]
    request("/bigquery-v1", b'{"calls":[[1]]}', 400)
    request("/v1/rates", json.dumps(rows * 2).encode(), 400)
    request("/v1/rates", b"x" * (service.MAX_BYTES + 1), 413)


def test_only_release_inputs_are_packaged(release):
    import subprocess

    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    assert revision in (release / "SOURCE.txt").read_text()
    assert f"/tree/{revision}/playground" in (release / "space/README.md").read_text()
    cloud = release / "cloud-run"
    assert {f.name for f in cloud.iterdir() if f.name != "__pycache__"} == {
        "Dockerfile", "service.py", "check_rates.py", "LICENSE"
    }
    for output, source in [
        ("cloud-run/check_rates.py", "skills/claim-audit/scripts/check_rates.py"),
        ("cloud-run/service.py", "deploy/claim-audit/service.py"),
        ("space/score.js", "playground/score.js"),
    ]:
        assert (release / output).read_bytes() == subprocess.check_output(
            ["git", "show", f"{revision}:{source}"], cwd=ROOT
        )
    with pytest.raises(FileExistsError):
        load_module(DEPLOY / "build.py").build(release)
