"""Regressions for withheld targets, informative controls and false certainty."""
import json
from pathlib import Path

from research.anabasis019 import reader, replay


def test_report():
    raw = Path(replay.__file__).with_name('report.json').read_text()
    assert json.dumps(replay.audit(), indent=2, sort_keys=True) + '\n' == raw


def test_three_old_counts_reconstruct_or():
    rows = list(reader.models(0xfffe))
    chosen = reader.minimum(reader.group(rows))
    assert chosen == 0b1011  # I, J and X alone positive. No target input.
    idx = reader.group(rows, chosen)
    assert len(idx) == 24
    for order, (record, truth) in zip(reader.ORDERS, rows, strict=True):
        assert len(record) == 14
        receipt = reader.select(record, chosen)
        assert receipt == tuple(order.index(s) + 1 for s in (1, 2, 4))
        assert reader.infer(idx, receipt) == {truth}
    assert not reader.infer(idx, (1, 1, 1))


def test_order_can_remain_hidden():
    rows = list(reader.models(0x9696))  # parity of I, J and X
    idx = reader.group(rows)
    assert reader.minimum(idx) == 0
    routes, sites, outside = reader.project(reader.infer(idx, (3,)*14))
    assert len(routes) == 6
    assert sites == {(7, 7)} and outside == {(True, True)}


def test_majority_old_evidence_resolves_external_use_but_not_order():
    rows = list(reader.models(0xe8e8))
    before = reader.project(reader.group(rows, 0)[()])
    after = reader.project(reader.group(rows)[rows[0][0]])
    assert before[2] == {(False, False), (True, True)}
    assert after[2] == {(False, False)}
    assert len(after[0]) == 2


def test_distinct_receipts_with_same_answers_may_merge():
    rows = list(reader.models(0xfffe))
    r1, t1 = rows[0]
    r2, t2 = rows[-1]
    idx = reader.group([(r1,t1), (r1,t2), (r2,t1), (r2,t2)])
    assert len(idx) == 2 and reader.minimum(idx) == 0


def test_drift_even_without_inspection_breaks_the_certificate():
    rows = list(reader.models(0xfffe))
    old_record, old_target = rows[0]
    post_order = reader.ORDERS[4]
    natural_future = rows[-1][1]
    # Two possible histories share every old count and the post-attempt order.
    evidence = (old_record, post_order)
    stable = (evidence, old_target)
    drift = (evidence, natural_future)
    assert stable[0] == drift[0]
    inferred = reader.infer(reader.group(rows), old_record)
    assert inferred == {stable[1]} and drift[1] not in inferred
