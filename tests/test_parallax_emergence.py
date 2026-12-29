import json
from pathlib import Path

from research.parallax.emergence import experiment as x


ROOT = Path(x.__file__).parent


def test_frozen_paths_and_transfer():
    grid = x.catalog()
    tree = x.plan(grid)
    assert list(x.archive(grid, tree)) == (ROOT / "decisions.txt").read_text().splitlines()
    counts = x.report()
    assert json.loads(json.dumps(counts)) == json.loads((ROOT / "counts.json").read_text())
    assert len(grid) == 1054
    assert counts["mapped_errors"] == counts["mixed"] == 0
    assert counts["delayed_errors"] == 5832 * 32
    assert counts["protected_loss"] == 10784
    assert counts["immediate_insufficient"] == 2056
    assert sum(v for k, v in counts["lead"].items() if k > 0) == 520


def test_every_node_and_probe_budget():
    # Use sets of possible YES worlds, independently compute the best split.
    grid = x.catalog()
    yes = [{t for t in grid if t & (1 << j)} for j in range(31)]
    def visit(tree, live):
        agreed, index, left, right = tree
        assert agreed == (len(set(map(x.partition, live))) == 1)
        if left is None:
            assert live == {index}
            return
        # Product is strictly increasing in the smaller side up to balance.
        assert index == max(range(31), key=lambda i: len(live - yes[i]) * len(live & yes[i]))
        visit(left, live - yes[index])
        visit(right, live & yes[index])
    visit(x.plan(grid), set(grid))
    assert len({t & 32767 for t in grid}) < len(grid)


def test_constant_law_and_complement():
    assert x.partition(0) == x.partition(2**31 - 1) == (0,) * 7
    assert x.predict(0, True) != x.predict(2**31 - 1, True)
    assert x.join((0, 0), (0, 1)) != (0, 0)


def test_no_extra_or_repeated_question():
    tree = x.plan(x.catalog())
    for table in x.catalog():
        used = set()
        def answer(i):
            assert 0 <= i < 31 and i not in used
            used.add(i)
            return (table >> i) % 2
        assert x.identify(tree, answer)[0] == table
