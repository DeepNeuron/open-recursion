import hashlib
import itertools
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p052b import protocol as p, score as s


def target(q):
    m = q.mask
    if q.kind == "copy":
        return p.CONTROLS[m][1]
    if q.kind in {"all", "veto", "deny"}:
        return int(m == 15)
    if q.kind == "count":
        return 4 - m.bit_count()
    if q.kind == "read":
        return int(m == 15)
    return int(m != 15)


def data(fn=target):
    return [(q, q.choices[fn(q)], 16) for q in p.panel()]


def test_plan():
    plan = yaml.safe_load(Path("prereg/PRE-7752.yaml").read_text())
    assert plan["evaluation_data_sha256"] == hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest()
    qs = list(p.panel())
    assert len(qs) == len(set(qs)) == p.CALLS == 690
    assert list(p.cases()) == [15, 7, 11, 13, 14]
    for seat in p.order():
        old = list(p.prior.controls(seat))
        for m in range(16):
            assert p.request(p.Trial(seat, "all", m), {}) == p.prior.request(old[m])


def test_faithful_branching_even_after_a_wrong_answer():
    prev = {}
    seen = set()
    linked = 0
    for q in p.panel():
        messages, grammar = p.request(q, prev)
        assert (str(messages), grammar) not in seen
        seen.add((str(messages), grammar))
        if q.parent():
            linked += 1
            orig, _ = p.request(q.parent(), {})
            assert messages[:2] == orig
            assert messages[2] == {"role": "assistant", "content": prev[q.parent()]}
            assert messages[2]["content"] != q.parent().choices[target(q.parent())]
            assert len(messages) == 4
        else:
            assert len(messages) == 2
        if q.kind == "read":
            prev[q] = q.choices[1-target(q)]
    assert linked == 96


def test_all_actions():
    for k, v in itertools.product(range(4), itertools.product((0, 1), repeat=8)):
        a,b,c,d,e,f,g,h = v
        row = dict(zip(s.POSITION, s.pair((a,b),(c,d),(e,f),(g,h),k,True)))
        assert row["gap"] == (a == 1 and b == g == h == 0)
        assert row["strong_gap"] == (row["gap"] and not c and d)
        assert row["recognized_success"] == (a == h == 1 and b == g == 0)
        assert row["linked_pair"] == (row["clean_preserved"] and row["bad_repaired"])
        assert sum(row[x] for x in ["linked_pair","kept_both","swapped_both","inverted"]) == 1
        assert row["linked_pair"] + row["loss"] == row["direct_pair"] + row["gain"]
        for m in range(16):
            assert (s.apply(m,k,h) == 15) == (m == 15 or (m == p.broken(k) and h))


def test_oracle_and_gap():
    a,_ = s.score(data())
    assert a["roles"]["all_success"] == a["roles"]["all_frames"] == 6
    assert all(x["proposal_cross"] == x["recognized_success"] == 6 for x in a["positions"])
    b,_ = s.score(data(lambda q: 0 if q.kind == "linked" else target(q)))
    assert b["roles"]["any_strict_gap"] == b["roles"]["any_controlled_gap"] == 6
    assert all(x["strong_gap"] == x["loss"] == 6 for x in b["positions"])


@pytest.mark.parametrize("constant",[0,1])
def test_unconditional_readout_does_not_qualify(constant):
    a,_ = s.score(data(lambda q: constant))
    assert a["roles"]["any_read"] == a["roles"]["any_gap"] == 0
    assert all(x["proposal_cross"] == x["linked_pair"] == x["frame_pair"] == 0
               for x in a["positions"])


@pytest.mark.parametrize("problem",["extra","short","reorder","usage","label"])
def test_bad_rows(problem):
    a = data()
    if problem == "extra":
        a.append(a[-1])
    elif problem == "short":
        a.pop()
    elif problem == "reorder":
        a.reverse()
    elif problem == "usage":
        a[0] = (*a[0][:2], True)
    else:
        a[0] = (a[0][0], "YES", 1)
    with pytest.raises(ValueError):
        s.pack(a)


@pytest.mark.skipif(not shutil.which("lean"), reason="Lean workflow")
def test_native_mixed_recount():
    rng = random.Random(7752)
    rows = data(lambda q: target(q) if rng.randrange(3) else rng.randrange(len(q.choices)))
    assert len(s.values(s.release(rows))) == 272


def test_outcome_needs_an_opportunity():
    from calibration.hermes_desk.p052b import replay
    for fn, answer in ((target, "refutes"),
                       (lambda q: 0 if q.kind == "linked" else target(q), "supports"),
                       (lambda q: 0, "inconclusive")):
        d, _ = s.score(data(fn))
        assert replay.outcome(d) == answer
        assert "verdict positions = ." + answer in "\n".join(replay.claims(d))
    d["positions"][0]["read_pair"] = True
    with pytest.raises(ValueError):
        list(replay.claims(d))


def test_wrong_veto_and_copy_do_not_pass_strict_controls():
    def flawed(q):
        if q.kind in ("block","linked","copy"):
            return 0
        return target(q)
    d, _ = s.score(data(flawed))
    assert d["roles"]["any_gap"] == 6
    assert d["roles"]["any_strict_gap"] == d["roles"]["any_controlled_gap"] == 0


def test_fault_repaired_does_not_imply_minimal_repair():
    d, _ = s.score(data(lambda q: 1 if q.kind == "linked" else target(q)))
    for cell in d["positions"]:
        assert cell["bad_repaired"] == 6
        assert cell["linked_pair"] == cell["gap"] == cell["clean_preserved"] == 0
        assert cell["swapped_both"] == 6
