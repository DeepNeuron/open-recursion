"""Validate the curated public record graph without opening external links."""

from pathlib import Path
import json
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1] / "playground" / "parallax"


def unique(pairs):
    obj = dict(pairs)
    assert len(obj) == len(pairs)
    return obj


def load():
    js = (ROOT / "records.js").read_text(encoding="utf-8")
    return json.loads(js.split("const PARALLAX = ", 1)[1].strip().removesuffix(";"),
                      object_pairs_hook=unique)


def test_public_sources_and_scope():
    data = load()
    assert data["provenance"]["scope"]
    assert len({c["id"] for c in data["cases"]}) == len(data["cases"])
    for doc in data["sources"].values():
        url = urlsplit(doc["url"])
        assert url.scheme == "https" and url.hostname and not url.username
        assert doc["title"] and doc["date"]
    for case in data["cases"]:
        assert case["reading"] and case["next"] and case["claim"]
        for node in case["nodes"]:
            assert node["source"] in data["sources"]
            assert node["locator"] and node["detail"] and node["limit"]
            assert node["kind"] in {"gap", "record", "statement", "reference", "check"}
            assert not ({"probability", "independence", "credibility", "witnessCount"} & node.keys())


def test_links_resolve_in_mobile_reading_order():
    for case in load()["cases"]:
        ids = [n["id"] for n in case["nodes"]]
        assert len(ids) == len(set(ids))
        assert case["focus"] in ids
        linked = set()
        pairs = set()
        for source, target, relation in case["edges"]:
            assert ids.index(source) < ids.index(target)
            assert relation and (source, target) not in pairs
            pairs.add((source, target))
            linked.update([source, target])
        assert linked == set(ids)
        positions = [node["at"] for node in case["nodes"]]
        for index, (x, y) in enumerate(positions):
            assert x in (0, 1, 2) and 0 <= y <= 2
            for other_x, other_y in positions[:index]:
                assert other_x != x or abs(other_y - y) >= 0.8


def test_question_and_basis_are_distinct():
    cases = {c["id"]: c for c in load()["cases"]}
    program = cases["program"]
    inputs = {a for a, b, _ in program["edges"] if b == "elizondo"}
    assert inputs == {"basis", "burchett"}
    assert next(n for n in program["nodes"] if n["id"] == "basis")["kind"] == "gap"
    assert {a for a, b, _ in cases["biology"]["edges"] if b in ("guardian", "time")} == {"answer"}
    assert ["analysis", "concurrence", "concurs with report"] in cases["metal"]["edges"]


def test_offline_assets_and_explicit_navigation():
    html = (ROOT / "index.html").read_text(encoding="utf-8")
    for name in ["app.js", "records.js", "style.css"]:
        assert (ROOT / name).is_file() and f'"{name}"' in html
    assert 'src="https:' not in html
    script = (ROOT / "app.js").read_text(encoding="utf-8")
    assert "fetch(" not in script and ".innerHTML" not in script
