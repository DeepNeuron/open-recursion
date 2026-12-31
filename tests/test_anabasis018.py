import json
from pathlib import Path

import pytest

from research.anabasis018 import reader, replay


def majority(inputs):
    return tuple(int((x & inputs).bit_count() >= 2) for x in range(16))


def test_registered_panel():
    raw = Path(replay.__file__).with_name('report.json').read_text()
    assert json.dumps(replay.audit(), sort_keys=True, indent=2) + '\n' == raw


def test_output_equivalence_and_distinct_executions():
    # I,J,X are voters. Y holds a perfect copy but is ignored.
    values = majority(7)
    family, words = reader.calibrate(values.__getitem__)
    assert family == (3, 5, 6)
    assert reader.plan(words)[0] == 2
    run = replay.simulator(values)
    assert run((0, 1, 2, 3)) == (3, 3)
    assert run((2, 0, 1, 3)) == (5, 5)
    assert all(values[x ^ b] == values[x] for b in reader.SITES for x in (0, 15))


def test_outside_required_without_a_unique_outside_site():
    family, _ = reader.calibrate(majority(13).__getitem__)
    assert family == (5, 9, 12)
    assert all(k & 12 for k in family)
    assert not any(all(k & s for k in family) for s in (4, 8))


def test_probe_reactivity_can_mislead():
    values = majority(7)
    _, words = reader.calibrate(values.__getitem__)
    run = replay.simulator(values)
    intact = run((2, 0, 1, 3))
    monitored = run((0, 1, 2, 3))
    inferred, _ = reader.identify(words, lambda g, j: bool(monitored[g] & (1 << j)))
    assert inferred == 0x33 and intact == (5, 5)


def test_one_voter_and_invalid_endpoints():
    assert reader.calibrate(lambda x: x % 2) == ((1,), (17,))
    with pytest.raises(ValueError):
        reader.calibrate(lambda x: 0)
    with pytest.raises(ValueError):
        reader.identify((), lambda g, j: False)
