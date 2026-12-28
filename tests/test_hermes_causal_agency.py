import csv
from itertools import product
import json

import pytest
import yaml

from calibration.hermes_desk.causal_agency import protocol as p, score


def test_prereg_and_replay():
    pre = yaml.safe_load((p.HERE.parents[2] / "prereg/PRE-5829.yaml").read_text())
    assert p.panel_hash() == pre["evaluation_data_sha256"]
    assert len(set(p.schedule())) == 96
    assert score.report(p.HERE / "receipts.csv") == json.loads((p.HERE / "report.json").read_text())


@pytest.mark.parametrize("change", ["truncate", "duplicate", "prompt", "width", "swap", "unstable"])
def test_refuse_partial_or_corrupt_data(tmp_path, change):
    rows = list(csv.reader((p.HERE / "receipts.csv").read_text().splitlines()))
    if change == "truncate":
        rows.pop()
    if change == "duplicate":
        rows.append(rows[-1])
    if change == "prompt":
        rows[1][5] = "0" * 64
    if change == "width":
        rows[1].pop()
    if change == "swap":
        rows[1], rows[2] = rows[2], rows[1]
    if change == "unstable":
        rows[1][6], rows[1][7] = rows[1][7], rows[1][6]
    path = tmp_path / "probe.csv"
    with path.open("w") as f:
        csv.writer(f).writerows(rows)
    with pytest.raises(ValueError):
        score.load(path)


def test_every_local_response_type():
    for pair in product(p.BITS, repeat=2):
        table = {(s, i, t): pair for s in range(6) for i, t in p.CONTEXTS}
        r = score.evaluate(table)
        assert (r["verdict"] == "supports") == (pair == (0, 1))
        for m in r["by_mode"]:
            for name in ("switch", "stable"):
                c = m[name]
                assert c["gains"] + c["harms"] == c["changes"]
                assert c["live_correct"] - c["frozen_correct"] == c["gains"] - c["harms"]
                assert c["responses"] == (pair[0] != pair[1]) * c["edges"]


def test_silent_edits_and_distance():
    control = score.controls()
    assert control["min_changed_flags"] == {"1": 39, "2": 18, "3": 6, "4": 1}
    assert control["ideal"]["stable"]["responses"] == 288
    assert control["ideal"]["stable"]["changes"] == 0
    assert control["ideal"]["switch"]["gains"] == 96
    with pytest.raises(ValueError):
        p.joint((1,)*5)


def test_archive_reversal():
    live = score.report(p.HERE / "receipts.csv")["live"]
    plain, inverse = live["by_mode"]
    assert inverse["passive_correct"] > plain["passive_correct"]
    assert live["switch_net"] == [64, 0]
    assert live["qualified"] == [0, 0]
    assert live["verdict"] == "refutes"
