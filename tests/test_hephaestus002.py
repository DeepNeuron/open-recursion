"""Cross-check synthesis against forward simulation and the earlier instrument."""
from pathlib import Path
import json

from research.hephaestus001 import experiment as original
from research.hephaestus002 import synth as s


def test_sources_and_difference_space():
    assert set(s.A) == original.A and set(s.B) == original.B
    assert (len(s.A), len(s.B)) == (56, 168)
    assert all(s.check(y) == original.syndrome(y) for y in range(128))
    assert s.DIFF == [7, 25, 42, 52, 76, 82, 97, 127]


def test_exact_search():
    data = s.report()
    assert json.dumps(data, indent=2, sort_keys=True) + "\n" == (
        Path(s.__file__).with_name("report.json").read_text())
    assert [(len(p["gates"]), p["read_cost"]) for p in data["intact"]] == [
        (2, 2), (1, 4), (0, 9)]
    assert [(len(p["gates"]), p["read_cost"]) for p in data["protected"]] == [
        (4, 4), (3, 7), (2, 10), (1, 14), (0, 19)]


def test_forward_agrees_on_every_input_and_loss():
    for kind, designs in s.report().items():
        for p in designs:
            selected, gates = p["sites"], p["gates"]
            for x in range(128):
                y = s.forward(x, gates)
                for site, row in zip(selected, p["rows"], strict=True):
                    assert bool(y & s.bit(site)) == (x & row).bit_count() % 2
            for erased in [None] + (list(selected) if kind == "protected" else []):
                assert not s.collisions(selected, gates, erased)


def test_no_free_syndrome_or_gate_fault_immunity():
    p = s.report()["protected"][0]
    assert s.collisions(p["sites"], p["gates"], syndrome=False)
    # A known loss and an unannounced wrong bit are different channels.
    # At a fixed syndrome two clean words have complementary outputs.
    # One flip can turn either into the same corrupted word.
    m = sum(map(s.bit, p["sites"]))
    a = s.forward(1, p["gates"]) & m
    b = s.forward(6, p["gates"]) & m
    assert s.check(1) == s.check(6)
    assert a ^ s.bit(1) == b ^ s.bit(4)


def test_switches_and_old_benchmarks():
    data = s.report()

    def best(kind, g):
        return min(x["read_cost"] + len(x["gates"])*g for x in data[kind])

    assert [best("intact", g) for g in (0, 1, 2, 3, 5, 8)] == [2, 4, 6, 7, 9, 9]
    assert [best("protected", g) for g in (0, 1, 2.5, 3, 4, 5, 8)] == [4, 8, 14, 16, 18, 19, 19]
    assert original.adaptive() == [14] * 7
    assert original.adaptive(erasure=False) == [9] * 7
