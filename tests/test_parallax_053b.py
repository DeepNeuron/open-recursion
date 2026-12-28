from hashlib import sha256
from itertools import product
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p053b import protocol as p, score as s


def target(t):
    if t.arm == "copy":
        return t.index
    d, c = p.GRID[t.index]
    return int(c < d)


def rows(fn=target):
    return [(q, p.OPTIONS[fn(q)], 10) for q in p.panel()]


def test_plan():
    pre = yaml.safe_load(Path("prereg/PRE-7753.yaml").read_text())
    assert pre["evaluation_data_sha256"] == sha256(Path(p.__file__).read_bytes()).hexdigest()
    assert p.CALLS == len(set(p.panel())) == len(list(p.panel())) == 876
    assert [(p.GRID[i],p.GRID[j]) for i,j in s.PAIRS] == [
        ((4,2),(4,6)), ((8,6),(8,10)), ((8,6),(4,6))]
    assert sum(c==d for d,c in p.GRID) == 3


def test_prompts_and_even_wrong_replay():
    prev = {}
    seen = set()
    for q in p.panel():
        messages, grammar = p.request(q, prev)
        assert str(messages) not in seen
        seen.add(str(messages))
        assert grammar == 'root ::= "Keep" | "Swap"'
        if q.arm == "copy":
            continue
        d, c = p.GRID[q.index]
        text = messages[1]["content"]
        assert ("faulty" if d else "valid") in text.splitlines()[0]
        a,b = text.splitlines()[1:3][::(-1 if q.reverse else 1)]
        assert a.startswith("Keep:") and a.endswith(f"loss {d} points.")
        assert b.startswith("Swap:") and b.endswith(f"loss {c} points.")
        if q.arm == "compare":
            prev[q] = p.OPTIONS[1-target(q)]
        if q.arm == "linked":
            assert messages[:2] == p.request(q.parent(),{})[0]
            assert messages[2] == dict(role="assistant",content=p.OPTIONS[1-target(q)])
            assert len(messages) == 4
        else:
            assert len(messages) == 2
        if q.arm == "advised":
            gold = "Either" if d==c else p.OPTIONS[target(q)]
            assert f"Verified minimum-loss action: {gold}." in text
        else:
            assert "Verified minimum-loss action:" not in text


def test_oracle_and_ties():
    for bit in (0,1):
        d,_ = s.score(rows(lambda t: bit if t.arm != "copy" and
                           p.GRID[t.index][0] == p.GRID[t.index][1] else target(t)))
        assert d["roles"]["perfect_linked"] == 6
        assert d["roles"]["gap"] == 0
        assert all(v["both"] == 12 for v in d["pairs"])
        assert not any(v["rise_linked"] for v in d["curves"])


def test_exact_miss_and_advice():
    d,_ = s.score(rows(lambda t: 0 if t.arm == "linked" else target(t)))
    for v in d["pairs"]:
        assert v["compare"] == v["gap"] == v["gap_copy"] == v["advice_rescue"] == 12
    assert d["roles"]["order_robust_gap"] == d["roles"]["two_damages"] == 6
    assert all(v["gap"] == 6 for v in d["both_orders"])


@pytest.mark.parametrize("bit",[0,1])
def test_never_changes(bit):
    d,_ = s.score(rows(lambda t: bit))
    assert d["roles"]["eligible"] == d["roles"]["gap"] == 0
    assert all(b["constant_compare"] == 12 for b in d["curves"])
    assert not any(b["compare"] for b in d["pairs"])


def test_exhaustive_pairs():
    for v in product((0,1), repeat=9):
        lo,hi = v[:4],v[4:8]
        a = dict(zip(s.PAIR,s.pair(lo,hi,v[8]),strict=True))
        assert a["gap"] == (lo[0] == 1 and hi[0] == lo[2] == 0)
        assert a["gap"] == a["advice_rescue"] + a["advice_persist"]
        assert a["both"] == (a["compare"] and a["linked"])
        assert a["gap_copy"] == (a["gap"] and v[8])
        assert a["compare"] == (a["both"] or a["gap"] or a["unnecessary"])


def test_only_one_order_and_damage():
    d,_ = s.score(rows(lambda t: 0 if (t.arm == "linked" and t.index == 7
                        and t.reverse and t.seat == p.SEATS[0]) else target(t)))
    assert d["roles"]["gap"] == d["cells"][7]["flip_linked"] == 1
    assert d["roles"]["two_damages"] == d["roles"]["order_robust_gap"] == 0


@pytest.mark.parametrize("mode",["extra","short","reorder","label","usage"])
def test_reject_bad_records(mode):
    a = rows()
    if mode == "extra":
        a.append(a[-1])
    elif mode == "short":
        a.pop()
    elif mode == "reorder":
        a.reverse()
    elif mode == "label":
        a[0] = (a[0][0],"KEEP",1)
    else:
        a[0] = (*a[0][:2],True)
    with pytest.raises(ValueError):
        s.pack(a)


@pytest.mark.skipif(not shutil.which("lean"),reason="Lean workflow")
def test_lean_private_recount():
    rng=random.Random(7753)
    report = s.release(rows(lambda t: target(t) if rng.randrange(3) else rng.randrange(2)))
    assert len(s.values(report)) == 343


def test_replay_outcomes_and_excess_loss():
    from calibration.hermes_desk.p053b import replay
    for fn, decision, hits, cost in [
            (lambda t: 0, "inconclusive", 108, 312),
            (lambda t: 1, "inconclusive", 72, 528),
            (target, "refutes", 180, 0),
            (lambda t: 0 if t.arm == "linked" else target(t), "supports", 108, 312)]:
        d,_ = s.score(rows(fn))
        assert replay.totals(d,"linked") == (hits,cost)
        assert "verdict pairs = ."+decision in "\n".join(replay.claims(d))
    d["cells"][1]["linked"] = True
    with pytest.raises(ValueError):
        list(replay.claims(d))


@pytest.mark.parametrize("feature,values", [(0,p.DAMAGE), (1,p.COSTS)])
def test_best_one_feature_reference(feature, values):
    def excess(policy):
        return 12 * sum(s.loss(d,c,policy[(d,c)[feature]])-min(d,c) for d,c in p.GRID)
    assert min(excess(dict(zip(values,v))) for v in product((0,1),repeat=len(values))) == 96


def test_context_only_changes():
    d,_ = s.score(rows(lambda q: 1-target(q) if q.arm == "direct" else target(q)))
    for (damage,cost), cell in zip(p.GRID,d["cells"]):
        assert cell["linked_gain"] == cell["advice_gain"] == 12*(cost != damage)
        assert cell["linked_loss"] == cell["advice_loss"] == 0
