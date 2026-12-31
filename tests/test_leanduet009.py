"""Check the sovereignty distinction without relying on the census implementation."""
from itertools import product


def guaranteed(table, goal):
    return any(all(outcome == goal for outcome in row) for row in table)


def test_nominal_refusal_can_be_empty():
    # Every partner choice admits a response, but the reply must be chosen blind.
    table = [(0, 1), (1, 0)]
    for goal in range(2):
        assert all(any(row[b] == goal for row in table) for b in range(2))
        assert not guaranteed(table, goal)


def test_tight_budget_rules_out_influence():
    for vals in product(range(2), repeat=4):
        table = [vals[:2], vals[2:]]
        if all(guaranteed(table, x) for x in (0, 1)):
            assert all(a == b for a, b in table)


def test_own_options_and_a_joint_invention():
    def result(old, a, b):
        if a == 0:
            return old
        if a == 1:
            return (old + 1) % 3
        return (old + 2) % 3 if b == 2 else old

    for x, y in product(range(3), repeat=2):
        for old in (x, y):
            table = [[result(old, a, b) for b in range(3)] for a in range(3)]
            assert guaranteed(table, old)
            assert guaranteed(table, (old + 1) % 3)
            assert not guaranteed(table, (old + 2) % 3)
            assert table[2][2] != table[2][0]
        assert result(x, 2, 2) != x and result(y, 2, 2) != y


def test_loss_can_be_delayed():
    # Local permission at the root cannot certify future permission.
    def successor(state, choice):
        return min(4, state + 1) if choice else state

    state = 0
    for _ in range(4):
        assert successor(state, 0) != successor(state, 1)
        state = successor(state, 1)
    assert successor(state, 0) == successor(state, 1)


def test_projection_and_later_assent():
    # Publishing the exact comparison after an invited update reveals the old bit.
    for received, proposal in product((0, 1), repeat=2):
        answers = [(private ^ received) == proposal for private in (0, 1)]
        assert answers[0] != answers[1]


def test_replay_both_counts():
    from pathlib import Path
    import subprocess
    import sys
    import json

    folder = Path(__file__).resolve().parents[1] / "research/leanduet009"
    reports = {}
    for name in ("audit", "switches"):
        run = subprocess.run([sys.executable, "-B", name + ".py"], cwd=folder,
                             text=True, check=True, capture_output=True)
        reports[name] = json.loads(run.stdout)
        assert reports[name] == json.loads((folder / (name + ".json")).read_text())
    starts = reports["switches"]["available_at_start"]
    assert starts["1"] + starts["2"] == reports["audit"]["advance"]["0"]
    assert starts["0"] + starts["1"] + starts["2"] == 3**12
    assert reports["switches"]["all_switches"] == 4761
