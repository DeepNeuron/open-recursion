import csv
from itertools import combinations, product
import json
from pathlib import Path

import pytest
import yaml

from research.geocentric import panel, score


def test_registration_and_replay():
    reg = yaml.safe_load(Path("prereg/PRE-8190.yaml").read_text())
    assert panel.schedule_hash() == reg["evaluation_data_sha256"]
    assert len(list(panel.schedule())) == 270
    expected = json.loads(score.RAW.with_name("report.json").read_text())
    assert score.report() == expected


@pytest.mark.parametrize("attack", ["missing", "duplicate", "hash", "width", "order", "bad_logit"])
def test_bad_record(tmp_path, attack):
    rows = score.RAW.read_text().splitlines()
    if attack == "missing":
        rows.pop()
    if attack == "duplicate":
        rows[2] = rows[1]
    if attack == "hash":
        rows[1] = rows[1].replace(rows[1].split(",")[3], "0" * 64)
    if attack == "width":
        rows[1] = rows[1].replace(",6,", ",9,", 1)
    if attack == "order":
        rows[1], rows[2] = rows[2], rows[1]
    if attack == "bad_logit":
        rows[-1] += "!"
    f = tmp_path / "bad.csv"
    f.write_text("\n".join(rows))
    with pytest.raises(ValueError):
        score.report(f)


def test_ties_and_perfect_reader(tmp_path):
    f = tmp_path / "control.csv"
    for correct in (False, True):
        with f.open("w") as out:
            writer = csv.writer(out)
            writer.writerow(panel.HEADER)
            for i, (seat, task, n, msg) in enumerate(panel.schedule()):
                k = i % 45
                if k < 7:
                    d = k
                elif k < 13:
                    d = (k - 7 + int(k < 9)) % 2
                elif k < 37:
                    d = (k - 13 + [2, 3, 5, 0][(k - 13) // 6]) % 6
                else:
                    d = (k - 37 + (k - 37) // 2) % 2
                # Make disallowed scores larger than every valid score.
                scores = [2 if j >= n else int(correct and j == d) for j in range(10)]
                writer.writerow([seat, task, n, panel.digest(msg), *scores])
        data = score.report(f)
        assert data["outcome"] == ("supports" if correct else "inconclusive")
        for r in data["roles"].values():
            assert r["total"] == (45 if correct else 12)


def traces(law, plan, stable):
    # A shared offset cancels from the complete vector relative to its first entry.
    for errors in product((-1, 0, 1), repeat=len(plan)):
        ys = [law[b] + e for b, e in zip(plan, errors, strict=True)]
        yield tuple(y - ys[0] if stable else y for y in ys)


def test_exhaustive_fixed_supports():
    f, p, g = {1: 6, 2: 6, 4: 6}, {1: 6, 2: 8, 4: 12}, {1: 6, 2: 14, 4: 6}
    for n in range(5):
        for bs in product(f, repeat=n):
            for stable in (True, False):
                forms = [set(traces(law, bs, stable)) for law in (f, p, g)]
                assert forms[0].isdisjoint(forms[1]) == (4 in bs and (not stable or 1 in bs))
                all_split = all(a.isdisjoint(b) for a, b in combinations(forms, 2))
                assert all_split == (4 in bs and 2 in bs and (not stable or 1 in bs))
