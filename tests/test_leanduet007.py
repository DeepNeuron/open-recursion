"""Black-box regressions against the frozen VI machines, independent of audit.py."""
import json
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "research"
M = json.loads((ROOT / "leanduet006/machines.json").read_text())
O, E, B = M["orbit"], M["echo"], M["B"]


def run(word):
    x = y = 4
    for k in word:
        x, y = (O[x], E[y]) if k == "A" else (B[x], B[y])
    return x, y


def rows():
    # One witness of length at most five for every synchronized pair.
    return {run(w) for n in range(6) for w in product("AB", repeat=n)}


def test_complete_product_without_private_names():
    edges = rows()
    assert len(edges) == 16
    assert all((O[x], E[y]) in edges and (B[x], B[y]) in edges for x, y in edges)
    assert edges == {(x, y) for x, y in product(range(8), repeat=2)
                     if (x // 4, O[x] // 4) == (y // 4, E[y] // 4)}


def test_no_stateless_translator_either_way():
    assert run("A") == (0, 0)
    assert run("BAA") == (3, 0)
    assert run("ABAAB") == (0, 3)


def test_clique_with_same_public_view():
    # Equal tags must stay equal under the common next A.
    block = [run(w) for w in ("AB", "ABA", "ABAA", "BAAB")]
    assert set(block) == set(product([5, 6], repeat=2))
    for u, v in product(block, repeat=2):
        if u == v:
            continue
        x, y = u
        a, b = v
        assert (x == a) != (y == b) or (O[x] != O[a] and E[y] == E[b])


def test_directional_bits_and_private_update():
    def left(x):
        return 1 ^ (x >> 2) ^ (x & 1)

    def right(y):
        return 1 ^ (y >> 2) ^ ((y >> 1) & 1)

    pairs = rows()
    assert (left(4), right(4)) == (0, 0)
    for x, y in pairs:
        assert (left(O[x]), right(E[y])) == (1 - left(x), 1)
        assert (left(B[x]), right(B[y])) == (left(x), 1 - right(y))
        assert left(O[x]) ^ right(E[y]) == left(x)
    for key in [lambda x, y: (x, right(y)), lambda x, y: (y, left(x)),
                lambda x, y: (x, left(x) ^ right(y)),
                lambda x, y: (y, left(x) ^ right(y))]:
        assert len({key(*row) for row in pairs}) == len(pairs)


def test_claim_agreement():
    pairs = rows()
    # Count exact Boolean dictionary entries by enumerating all source claims.
    def consistent(mask):
        return all(((mask >> x) & 1) == ((mask >> z) & 1)
                   for x, y in pairs for z, w in pairs if y == w)

    assert sum(map(consistent, range(256))) == 16


def test_complaint_cases_and_replay():
    import subprocess
    import sys

    base = ROOT / "leanduet007"
    result = subprocess.run([sys.executable, "bridge.py"], cwd=base, check=True,
                            text=True, capture_output=True)
    cases = json.loads(result.stdout)
    assert cases == json.loads((base / "cases.json").read_text())
    assert cases[0]["possible"] == [False, True]
    assert cases[1]["missing"] == [0]
    assert all(case["review"] for case in cases[:3])
    assert not cases[3]["review"]


def test_tracker_uniqueness_count():
    import subprocess
    import sys

    base = ROOT / "leanduet007"
    result = subprocess.run([sys.executable, "audit.py"], cwd=base, check=True,
                            text=True, capture_output=True)
    counts = json.loads(result.stdout)
    assert counts == json.loads((base / "audit.json").read_text())
    assert [r["both"] for r in counts["trackers"]] == [0, 0, 0, 6]
