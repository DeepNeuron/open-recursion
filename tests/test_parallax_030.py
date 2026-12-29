"""Verify the finite identification task separately from model inference."""
from collections import Counter
import json
import shutil

import pytest
import yaml

from calibration.hermes_desk.p030 import benchmark as b, certificate, lab, panel
from calibration.hermes_desk.p030 import protocol as p

LOG = p.HERE / "calls.jsonl"
ROOT = p.HERE.parents[2]


@pytest.mark.skipif(not shutil.which("lean"), reason="Requires Lean 4.19.0")
def test_lean():
    certificate.check()


def test_panel_generation_and_symmetry():
    plan = yaml.safe_load((ROOT / "prereg/PRE-0031.yaml").read_text())
    assert p.panel_hash() == plan["evaluation_data_sha256"]
    assert len(set(lab.RULES)) == 54
    seen = {min(panel.shape(info[2].split(), p) for p in panel.ORDERS)
            for info in panel.prior.RIGS.values()}
    for k, (routes, tariffs) in panel.PANEL.items():
        key = min(panel.shape(routes, p) for p in panel.ORDERS)
        assert key not in seen
        seen.add(key)
        for c in panel.KINDS:
            group, fixed = lab.oracle(k, c)
            assert group == ((panel.CASES,) if c == "rigid" else (panel.CASES, panel.SWAP))
            minima, bank = panel.bank(k, c)
            assert len(bank) >= 2
            assert bool(fixed) == (c != "blocked")
            assert (len(fixed) == len(bank)) == (c == "rigid")
            if c == "blocked":
                _, totals, _ = panel.efficient(routes, tariffs[c])
                table = certificate.pair_table(panel.menu(k, c))
                pairs = next(set(vs) for s, vs in table if tuple(s) == panel.CASES)
                assert pairs == {v[:2] for v in totals}
                assert all(a != b for a, b in pairs)
            assert tuple(next(n for s, n in table if tuple(s) == panel.CASES)
                         for table in certificate.bounds(panel.menu(k, c))) == minima


@pytest.mark.parametrize("rig", panel.HELD)
def test_direct_display_replay(rig):
    """Rebuild all frames in displayed coordinates, then undo the relabeling."""
    for c in panel.KINDS:
        m = panel.menu(rig, c)
        vectors = tuple(panel.bank(rig, c)[1])
        actual = {r: set() for r in lab.RULES}
        for j, cols in enumerate(panel.ORDERS):
            rows = panel.prior.ORDERS[(37*j+29) % 5040]
            shown = [(price, "".join(bits[i] for i in cols)) for a in rows
                     for price, _, _, bits in [m[panel.prior.LETTERS[a]]]]
            # Different implementation of the four statistics.
            cost = [sum(price for price, bits in shown if bits[i] == "1") for i in panel.CASES]
            degree = [sum(bits[i] == "1" for _, bits in shown) for i in panel.CASES]
            tables = {p: sorted((fee, "".join(bits[i] for i in p)) for fee, bits in shown)
                      for p in panel.ORDERS}
            for key in lab.KEYS:
                if key == "P":
                    ranks = tables
                elif key == "R":
                    ranks = {p: sorted(row for _, row in t) for p, t in tables.items()}
                elif key in "CD":
                    ranks = {p: tuple((cost if key == "C" else degree)[i] for i in p)
                             for p in panel.ORDERS}
                else:
                    ranks = {p: p if key == "L" else () for p in panel.ORDERS}
                lowest = min(ranks.values())
                orders = [tuple(cols[i] for i in p) for p in panel.ORDERS if ranks[p] == lowest]
                signatures = {v: [tuple(v[i] for i in order) for order in orders] for v in vectors}
                for gate in lab.FILTERS:
                    allowed = [v for v, sig in signatures.items() if gate == "B" or
                               (gate == "S" and len(orders) == 1) or
                               (gate == "F" and all(x == sig[0] for x in sig))]
                    allowed.sort(key=lambda v: signatures[v][0])
                    for pick in lab.PICKS:
                        chosen = None
                        if allowed and (pick != "O" or len(allowed) == 1):
                            chosen = allowed[-1 if pick == "X" else 0]
                        actual[key+gate+pick].add(chosen)
        for r, results in actual.items():
            assert results == set(lab.outputs(rig, c, r).values())


def test_feedback_isolation(monkeypatch):
    trial = lab.trial

    def practice_only(k, c, r):
        assert k in panel.PRACTICE
        return trial(k, c, r)

    lab.feedback.cache_clear()
    monkeypatch.setattr(lab, "trial", practice_only)
    books, _ = p.replay()
    for f, arms in books.items():
        assert set(panel.practice(f)).isdisjoint(b.rigs(f))
        assert all(panel.prior.RIGS[k][0] != f for k in panel.practice(f))
        start = arms["shared"][:1]
        assert all(history[:1] == start for history in arms.values())
        for s in p.SEATS:
            private, shared, aggregate = [p.board(f, s, a, start) for a in p.ARMS]
            assert private == shared[:1]
            assert len(shared) == 6
            assert aggregate == [(n, role, r, values[:1]) for n, role, r, values in shared]
            assert all(sum(values) == 6 for *_, values in shared)


@pytest.mark.parametrize("field", ("id", "input", "answer", "model", "out_tokens", "short", "extra"))
def test_reject_corrupt_log(tmp_path, field):
    rows = LOG.read_text().splitlines()
    if field == "short":
        rows.pop()
    elif field == "extra":
        rows.append(rows[0])
    else:
        rows[0] = json.dumps(dict(json.loads(rows[0]), **{field: "invalid"}))
    path = tmp_path / "bad.jsonl"
    path.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        p.replay(path)


def test_registered_outcome():
    r = b.score()
    assert r["usage"] == dict(calls=126, ms=66729, in_tokens=31352, out_tokens=377)
    assert r["outcome"] == "supports"
    assert r["winners"] == ["PFM", "PFX"]
    assert Counter(row[3] for row in r["hits"]) == {"PFX": 8}
    assert [r["stats"][a]["complete"] for a in b.PRIMARY] == [1, 0, 2, 1]
    assert [r["stats"][a]["passed"] for a in b.PRIMARY] == [40, 34, 44, 42]
    assert r["stats"]["shared"]["team"]["passed"] == 13
    assert r["practice_winner"]["passed"] == 18
    assert r["catalog"]["PSM"]["miss"] == 6
    assert r["catalog"]["LBM"]["drift"] == 18
    assert {s for s, v in r["stats"]["shared"]["by_fold"]["healthcare"].items()
            if v == 6} == {"momentum", "alerts"}
    assert all(row["passed"] + row["miss"] + row["drift"] == 108
               for row in r["stats"].values())
