"""Independent short-word regression checks for the VI control panel."""
from itertools import product
from pathlib import Path
import json
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1] / "research" / "leanduet006"
M = json.loads((HERE / "machines.json").read_text())
IDENTITY = list(range(8))


def final(model, word, control=IDENTITY):
    x = 4
    transitions = dict(A=M[model], B=M["B"], C=control)
    for letter in word:
        x = transitions[letter][x]
    return x


def test_both_syntheses_replay():
    result = subprocess.run([sys.executable, "synth.py"], cwd=HERE, text=True,
                            capture_output=True, check=True)
    assert json.loads(result.stdout) == M
    for i, model in enumerate(("orbit", "echo")):
        for state, word in M["reachable"][i].items():
            assert final(model, word) == int(state)
    assert [len(set(M[k])) for k in ("orbit", "echo")] == [8, 4]


def test_old_quotient_and_collision():
    def view(x):
        return (x // 4, (x // 2 % 2) ^ (x % 2))
    for x, y in product(range(8), repeat=2):
        if view(x) == view(y):
            assert view(M["orbit"][x]) == view(M["echo"][y])
            assert view(M["B"][x]) == view(M["B"][y])
    assert final("orbit", "A") != final("orbit", "BAA")
    assert final("echo", "A") == final("echo", "BAA")


def test_reversible_probes_are_shortest():
    for control, word in (([0, 3, 2, 1, 4, 7, 6, 5], "BAACA"),
                          ([0, 1, 2, 3, 4, 5, 7, 6], "ABAACA")):
        assert all(control[control[i]] == i and control[i] // 4 == i // 4
                   for i in range(8))
        for n in range(len(word)):
            for w in product("ABC", repeat=n):
                assert final("orbit", w, control) // 4 == final("echo", w, control) // 4
        assert final("orbit", word, control) // 4 == 1
        assert final("echo", word, control) // 4 == 0
