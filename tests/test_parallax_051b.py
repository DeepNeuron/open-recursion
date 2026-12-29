from collections import Counter
import hashlib
import itertools
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p051b import protocol as p, score as s


def rows(fn):
    return [(q, p.OPTIONS[fn(q)], 17) for q in p.panel()]


def oracle():
    out = {}
    for seat in p.order():
        for n, (_, _, k) in enumerate(p.BLOCKS):
            for i, item in enumerate(p.block(seat, n)[:4]):
                checks = [m[x] == y for m, x, y in zip(item.maps, item.path[:-1], item.path[1:])]
                for q, v in zip(p.probes(seat, n, i), [all(checks), checks[k-1], *checks], strict=True):
                    assert out.setdefault(q, v) == v
        for q, v in zip(p.controls(seat), [all(x) for x in p.MASKS]+[False, True], strict=True):
            out[q] = v
    return out


def test_frozen():
    plan = yaml.safe_load(Path("prereg/PRE-7751.yaml").read_text())
    assert plan["evaluation_data_sha256"] == hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest()
    roster = list(p.panel())
    assert len(set(roster)) == p.CALLS == 1129
    assert Counter(q.kind for q in roster) == dict(chain=288, focus=288, local=445,
                                                    given=96, copy=12)
    assert set(roster) == oracle().keys()
    assert len({str(p.request(q)) for q in roster}) == len(roster)


def test_cross_and_rendering():
    for seat in p.order():
        for n, (bank, kind, k) in enumerate(p.BLOCKS):
            for i, j in p.PAIRS:
                a, b = (p.block(seat, n)[z] for z in (i, j))
                assert a.maps == b.maps and a.path[::4] == b.path[::4]
                assert not a.errors()
                assert b.errors() == ((k,) if kind == "merge" else (k, k+1))
                for idx in (i, j):
                    whole, focus, *steps = p.probes(seat, n, idx)
                    assert p.request(whole) == p.base.request(p.base.Trial(seat, n, idx, 0))
                    assert focus.text.startswith(whole.text.split("Does every")[0])
                    assert f"only step {k}," in focus.text
                    for z, step in enumerate(steps):
                        lines = step.text.splitlines()
                        assert len(lines) == 4
                        assert lines[1][3:] == whole.text.splitlines()[1+z][3:]
                        path = whole.text.splitlines()[5].split(": ")[1].split(" -> ")
                        assert lines[2] == "Proposed path: " + " -> ".join(path[z:z+2])


def test_perfect_steps_with_endpoint_only_verdict():
    gold = oracle()
    r, _ = s.score(rows(lambda q: q.kind == "chain" or gold[q]))
    assert set(r["roles"].values()) == {6}
    for b in r["blocks"]:
        assert b["matched_accept_both"] == b["witness_given_reject"] == 12
        assert b["global_pair"] == b["clean_reverse"] == 0


def test_perfect_verifier():
    r, _ = s.score(rows(oracle().__getitem__))
    assert r["roles"]["any_witness"] == 0
    assert all(b["global_pair"] == b["both_exact"] == 12 for b in r["blocks"])


@pytest.mark.parametrize("value", [False, True])
def test_constants_fail(value):
    r, _ = s.score(rows(lambda q: value))
    assert not any(r["roles"].values())
    assert all(b["witness"] == b["focus_pair"] == b["local_pair_at_fault"] == 0
               for b in r["blocks"])


def test_compare_exhaustive():
    vectors = list(itertools.product((False, True), repeat=6))
    for _, kind, k in p.BLOCKS[:6]:
        gold = tuple(i != k and (kind == "merge" or i != k+1) for i in range(1, 5))
        for a, b in itertools.product(vectors, repeat=2):
            v = dict(zip(s.FIELDS, s.compare(gold, a, b, False), strict=True))
            assert v["witness"] == (b[2:] == gold and b[0])
            assert v["matched_accept_both"] == (v["witness"] and a[0] and all(a[2:]))
            if v["matched_accept_both"]:
                assert v["local_pair_at_fault"] and v["any_local_no_accepted"]
            assert v["valid_steps_accepted"] <= 4+sum(gold)
            assert v["invalid_steps_rejected"] <= 4-sum(gold)


@pytest.mark.parametrize("mutation", ["missing", "extra", "order", "bad", "usage"])
def test_fail_closed(mutation):
    data = rows(lambda q: False)
    if mutation == "missing":
        data.pop()
    elif mutation == "extra":
        data.append(data[-1])
    elif mutation == "order":
        data.reverse()
    elif mutation == "bad":
        data[0] = (data[0][0], "YES", 1)
    else:
        data[0] = (data[0][0], "Yes", True)
    with pytest.raises(ValueError):
        s.pack(data)


@pytest.mark.skipif(not shutil.which("lean"), reason="checked in the Lean job")
def test_lean_recounts_mixed_panel():
    gold = oracle()
    rng = random.Random(51)
    data = rows(lambda q: gold[q] if rng.randrange(4) else rng.choice([False, True]))
    assert len(s.values(s.release(data))) == 239


def test_reference_reuses_identical_answers():
    from fractions import Fraction
    from calibration.hermes_desk.p051b import reference
    h = reference.histogram()
    assert h == {(5, 7, 8): 125, (5, 6, 7): 12, (5, 5, 6): 5, (4, 6, 7): 2}
    assert reference.expectation(h) == (Fraction(73, 16), Fraction(173, 128), Fraction(173, 256))
    # Exhaust all assignments on each padded event space, including duplicate requests.
    for ks in h:
        for k in ks:
            assert sum(all(bits[:k]) for bits in itertools.product([False, True], repeat=10)) == 2**(10-k)


def test_public_schema():
    from calibration.hermes_desk.p051b import replay
    data, _ = s.score(rows(oracle().__getitem__))
    assert "supported cells = false" in "\n".join(replay.claims(data))
    data["blocks"][0]["witness"] = True
    with pytest.raises(ValueError):
        list(replay.claims(data))
    data["blocks"][0]["witness"] = 0
    data["mask_yes"].pop()
    with pytest.raises(ValueError):
        list(replay.claims(data))
