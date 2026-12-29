from collections import Counter
from dataclasses import replace
import hashlib
import itertools
import json
from pathlib import Path
import random
import shutil

import pytest
import yaml

from calibration.hermes_desk.p047 import protocol as p, score


def fake(seed):
    rng = random.Random(seed)

    def respond(model, messages, grammar):
        return rng.choice([json.loads(x) for x in grammar.split(" ::= ")[1].split(" | ")]), 64
    return respond


def panel():
    return [p.play(s, fake(i)) for i, s in enumerate(p.order())]


def test_no_confounded_joint_product_and_balanced_labels():
    assert p.CALLS == 1524 and p.PAIRS == 108
    assert Counter(p.MODELS) == {"qwen": 2, "qwen3": 2, "smol": 2}
    assert len(set(p.order())) == 6
    assert len({p.decode(s, "XY") for s in p.order()}) == 6
    for seat in p.order():
        assert len(set(p.panel(seat))) == 18
        for bank in p.BANKS:
            cases = [c for c in p.panel(seat) if c.bank == bank]
            assert Counter(map(p.target, cases)) == Counter(p.OUTPUTS)
            for c in cases:
                assert all(0 < x < 9 for x in (c.before, c.immediate, c.later))
                for key in p.KEYS:
                    a, b = [p.question(c, n, p.note(key)) for n in (0, 9)]
                    assert a[1]["content"].replace("0", "9") == b[1]["content"]


def test_separate_memory_channel_and_no_practice_rows():
    for first, second in itertools.product(p.KEYS, repeat=2):
        cards = [p.memory(k, first, second) for k in p.ARMS]
        assert cards[:2] == ["", ""]
        assert cards[3:] == [p.note(first), p.note(second), p.note("BI"), p.note("IB")]
        assert all(not any(c.isdigit() for c in note) for note in cards)
    for seat in p.order():
        calls = []

        def recording(model, messages, grammar):
            calls.append(messages)
            return fake(len(calls))(model, messages, grammar)

        s = p.play(seat, recording)
        assert len(calls) == s.calls == 254
        assert len(calls[37]) == 4 and p.COACHING in calls[37][-1]["content"]
        assert p.COACHING not in calls[36][-1]["content"]
        assert sorted(map(str, calls[:36])) == sorted(map(str, calls[-36:]))
        for msg in calls[:36]+calls[38:]:
            assert [x["role"] for x in msg] == ["system", "user"]
            assert "Practice only" not in str(msg)
            assert p.COACHING not in str(msg)
        expected = [p.question(c, j, p.memory(a, s.first, s.revised))
                    for c in p.panel(seat) for j in (0, 9) for a in p.ARMS]
        assert Counter(map(str, calls[:36]+calls[38:])) == Counter(map(str, expected))


def test_constant_policy_floor_and_all_gold_control():
    for oracle in (False, True):
        data = []
        for s in panel():
            fixed = []
            for pair in s.pairs:
                c = pair.case
                k = "".join("DSE"[(c.later > n)-(c.later < n)+1]
                            for n in (c.before, c.immediate)) if oracle else "DS"
                fixed.append(replace(pair, answers=((k, k),)*7))
            data.append(replace(s, pairs=tuple(fixed)))
        report = score.pool(data, 1524)
        for arm in report["arms"].values():
            for cell in arm.values():
                assert cell["both"] == (54 if oracle else 6)
                assert cell["exact"] == 2*cell["both"]
                assert cell["learning"] == cell["retention"] == (108 if oracle else 36)
                assert cell["flips"] == cell["gained"] == cell["lost"] == 0
        assert report["reset_drift"] == 0


def test_improved_singles_can_hide_no_robust_success():
    sessions = panel()
    for i, s in enumerate(sessions):
        pairs = []
        for r in s.pairs:
            correct = p.target(r.case)
            wrong = next(x for x in p.OUTPUTS if x != correct)
            pairs.append(replace(r, answers=((wrong, wrong),)*4 +
                                 ((correct, wrong),)+((wrong, wrong),)*2))
        sessions[i] = replace(s, pairs=tuple(pairs))
    report = score.pool(sessions, 1524)
    for cell in report["arms"]["coached"].values():
        assert cell["exact"] == cell["flips"] == 54
        assert cell["both"] == cell["gained"] == 0


@pytest.mark.parametrize("answer,tokens", [("DD ", 1), ("E", 1), ("EE", True),
                                           ("EE", 0), ("EE", 2049)])
def test_invalid_output_stops(answer, tokens):
    with pytest.raises(ValueError):
        p.play(p.order()[0], lambda *args: (answer, tokens))


def test_reject_missing_duplicate_reordered_or_invented_calls():
    data = panel()
    s = data[0]
    for malformed in (data[1:], data+[s], data[::-1], [s]+data[:-1]):
        with pytest.raises(ValueError):
            score.pool(malformed, 1524)
    for edit in (dict(first="BB"), dict(revised="A"), dict(calls=255), dict(tokens=True),
                 dict(pairs=s.pairs[::-1]), dict(pairs=s.pairs[:-1]),
                 dict(pairs=(replace(s.pairs[0], answers=(("DE", "X"),)*7),)+s.pairs[1:])):
        with pytest.raises(ValueError):
            score.pool([replace(s, **edit)]+data[1:], 1524)
    with pytest.raises(ValueError):
        score.pool(data, 1523)


def test_paired_balance_and_release_surface():
    report = score.pool(panel(), 1524)
    assert len(score.values(report)) == 118
    assert set(report) == {"pairs", "calls", "tokens", "cards", "reset_drift",
                           "arms", "coached_vs"}
    for a, banks in report["arms"].items():
        for bank, cell in banks.items():
            base = report["arms"]["reset"][bank]
            assert cell["both"] + cell["lost"] == base["both"] + cell["gained"]
    for a, cell in report["coached_vs"].items():
        total = lambda k: sum(x["both"] for x in report["arms"][k].values())
        assert total("coached")-total(a) == cell["gain"]-cell["loss"]
    for tag in (*p.SEATS, *p.MODELS):
        assert tag not in json.dumps(report)


@pytest.mark.skipif(not shutil.which("lean"), reason="separate pinned Lean job")
def test_distinct_scripted_margins_crosscheck_in_lean():
    data = panel()
    assert score.release(data, 1524) == score.pool(data, 1524)


def test_registration():
    root = Path(__file__).resolve().parents[1]
    pre = yaml.safe_load((root/"prereg/PRE-4747.yaml").read_text())
    assert hashlib.sha256(Path(p.__file__).read_bytes()).hexdigest() == pre["evaluation_data_sha256"]
    assert pre["hypothesis"] == "H-4747"


def test_public_margin_checks_and_registration():
    from calibration.hermes_desk.p047 import published
    import copy

    report = json.loads((score.HERE/"pooled.json").read_text())
    root = score.HERE.parents[2]
    result = yaml.safe_load((root/"results/RES-4747.yaml").read_text())
    counts = report["arms"]
    total = {k: sum(c["both"] for c in cells.values()) for k, cells in counts.items()}
    success = all(total["coached"] > total[k] for k in ("reset", "self", "neutral"))
    success &= all(counts["coached"][k]["both"] > counts["reset"][k]["both"]
                   for k in p.BANKS)
    assert result["prereg"] == "PRE-4747"
    assert result["outcome"] == ("supports" if success else "refutes")
    assert f"= {str(success).lower()}" in list(published.claims(report))[-2]
    for artifact in result["reproduction"]["artifacts"]:
        assert hashlib.sha256((root/artifact["path"]).read_bytes()).hexdigest() == artifact["sha256"]
    for field, bad in (("calls", 1523), ("pairs", 109), ("tokens", True),
                       ("reset_drift", 217), ("private", [])):
        with pytest.raises(ValueError):
            list(published.claims({**report, field: bad}))
    wrong = copy.deepcopy(report)
    wrong["cards"]["after"] += 1
    with pytest.raises(ValueError):
        list(published.claims(wrong))
    wrong = copy.deepcopy(report)
    wrong["arms"]["coached"]["routes"]["both"] = "0"
    with pytest.raises(ValueError):
        list(published.claims(wrong))


def test_no_aggregate_only_shortcut():
    # Best constant and best policy seeing only one correct direction.
    for seat in p.order():
        for bank in p.BANKS:
            answers = [p.target(c) for c in p.panel(seat) if c.bank == bank]
            assert max(answers.count(x) for x in p.OUTPUTS) == 1
            for j in (0, 1):
                assert sum(max(answers.count(x) for x in p.OUTPUTS if x[j] == d)
                           for d in "DSE") == 3
