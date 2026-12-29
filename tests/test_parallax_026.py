"""Check predictions, policy replay, independent enumeration and Lean binding."""
from collections import defaultdict
from fractions import Fraction
from hashlib import sha256
from itertools import combinations, product
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p026 import benchmark as b, certificate, lab, protocol as p, view

ROOT = p.HERE.parents[2]
LOG = p.HERE / "calls.jsonl"


def test_frozen_panel_and_transport_prefixes():
    for n in (25, 26, 27):
        plan = yaml.safe_load((ROOT / f"prereg/PRE-{n:04}.yaml").read_text())
        assert plan["evaluation_data_sha256"] == p.panel_hash()
    rows = LOG.read_bytes().splitlines(keepends=True)
    assert len(rows) == p.CALLS == 258
    assert len({json.loads(line)["id"] for line in rows}) == 258
    for n, rid in ((86, 24), (150, 25)):
        digest = sha256(b"".join(rows[:n])).hexdigest()
        assert digest in (ROOT / f"results/RES-{rid:04}.yaml").read_text()


@pytest.mark.parametrize("family", lab.old.BANKS)
def test_aliases_and_predictions(family):
    old = lab.old
    cal = old.panel(family, 0)
    panel = [row for n in old.PHASES for row in old.panel(family, n)]
    worlds = lab.candidates(family)
    assert len(set(w for _, w in worlds)) == (2 if family == "shutter" else 4)
    assert sum(w == "".join(y for _, y in panel) for _, w in worlds) == 1
    for (a, d), word in worlds:
        pair = old.fit([("", a), ("", d)], cal)
        assert all(old.predict(pair, x) == y for x, y in cal)
        assert word == "".join(old.predict(pair, x) for x, _ in panel)
    indices = {x: i for i, (x, _) in enumerate(panel)}
    for raw, mask, bits in lab.experiments(family):
        assert indices[raw] >= 16
        assert bits == "".join(str(int(w[indices[raw]] in mask)) for _, w in worlds)
    if family != "shutter":
        a, d = (lab.TASKS[family + suffix] for suffix in ("_a", "_b"))
        assert {k: v[1:] for k, v in a.items()} == {k: v[1:] for k, v in d.items()}


def enumerate_prices(menu, indices):
    """Enumerate every individual decision tree, retaining multiplicity."""
    if len(indices) == 1:
        return [(0, Fraction(1))]
    splits = []
    for price, _, _, bits in menu.values():
        left = {i for i in indices if bits[i] == "0"}
        if left and left != indices:
            splits.append((price, left, indices - left))
    result = []
    for price, left, right in splits:
        for (x, px), (y, py) in product(enumerate_prices(menu, left), enumerate_prices(menu, right)):
            result.append((price + max(x, y), px * py / len(splits)))
    return result


@pytest.mark.parametrize("menu", lab.TASKS.values(), ids=lab.TASKS)
def test_every_tree_and_batch(menu):
    worlds = set(lab.root(menu))
    dist = defaultdict(Fraction)
    for price, weight in enumerate_prices(menu, worlds):
        dist[price] += weight
    assert sum(dist.values()) == 1
    assert dist == b.random_law(menu)
    best, tree, _, _ = b.solve(menu)
    assert min(dist) == best == max(b.costs(menu, tree))
    # Independent pair-cover formulation of nonadaptive identification.
    covers = [(price, {(i, j) for i, j in combinations(sorted(worlds), 2) if bits[i] != bits[j]})
              for price, _, _, bits in menu.values()]
    batches = [sum(p for p, _ in group) for k in range(1, len(covers) + 1)
               for group in combinations(covers, k) if
               set.union(*(pairs for _, pairs in group)) == set(combinations(sorted(worlds), 2))]
    assert best <= min(batches) == b.fixed(menu)[0]


def test_controls_and_dawn():
    assert b.fixed(lab.LOCKED) is b.solve(lab.LOCKED) is None
    assert lab.available(lab.LOCKED, (0, 1)) == []
    menu = lab.TASKS["dawn_b"]
    assert b.solve(menu)[:3] == (3, ("D", ("B", 0, 1), ("C", 2, 3)), ["D"])
    assert max(b.costs(menu, b.greedy(menu))) == b.fixed(menu)[0] == 4
    with pytest.raises(ValueError, match="diagnosis"):
        b.costs(menu, ("D", 0, 2))


@pytest.mark.parametrize("change", ("input", "id", "model", "answer", "ms", "missing", "extra"))
def test_reject_corruption(tmp_path, change):
    rows = LOG.read_text().splitlines()
    if change == "missing":
        rows.pop()
    elif change == "extra":
        rows.append(rows[0])
    else:
        rows[0] = json.dumps(dict(json.loads(rows[0]), **{change: "invalid"}))
    path = tmp_path / "bad.jsonl"
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        p.replay(path)


def test_live_and_certificate_binding():
    report = b.score()
    assert len(report["cases"]) == 15
    assert certificate.render(report) == certificate.SOURCE.read_text()
    report["cases"]["dawn_a"]["worst"]["quotes"] += 1
    assert certificate.render(report) != certificate.SOURCE.read_text()
    assert "/* DATA */" not in view.build()


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean 4.19.0 not installed")
def test_kernel():
    certificate.check()


def test_registered_comparison_and_switches():
    report = b.score()
    assert report["live"] == 905
    assert report["totals"] == {
        "quotes": 164, "charts": 137, "momentum": 159, "tape": 145,
        "scanner": 142, "alerts": 158, "oracle": 88, "cheapest": 108,
        "balanced": 90, "batch": 104, "random": "1180259/7560"}
    assert report["switches"] == {"dawn": [], "drift": [], "arc": []}
    assert sum(report["optimal"][r] for r in p.SEATS) == 4
    assert report["optimal"]["balanced"] == 13
    assert report["outcome"] == "refutes"
