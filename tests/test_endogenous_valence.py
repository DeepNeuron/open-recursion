"""External checks for the fixed symmetric race and history census."""
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parents[1] / "research/parallax/endogenous_valence"


def check(body):
    subprocess.run([sys.executable, "-c", "from census import *\n" + body],
                   check=True, cwd=HERE)


def test_full_replay():
    assert subprocess.check_output([sys.executable, "census.py"], cwd=HERE) == (
        HERE / "census.json").read_bytes()


def test_explicit_digit_simulation_on_all_bijections():
    check("""
for f in rules():
    if len(set(f)) != 7:
        continue
    observed = Counter()
    for digits in product(range(4), repeat=6):
        q = 3
        word = ""
        for d in digits:
            visit = free_visit(q, d)
            word += visit
            q = step(f, q, visit)
        observed[word] += 1
    assert observed == {w: path(f,w)[1] for w in WORDS}
""")


def test_flip_entire_stream():
    check("""
for f in rules():
    for q,d in product(range(7),range(4)):
        x = free_visit(q,d)
        y = free_visit(6-q,d^1)
        assert x != y
        assert step(f,q,x) + step(f,6-q,y) == 6
""")


def test_price_ties_and_toll_monotonicity():
    check("""
for q in range(7):
    for p in PRICES:
        if abs(6-2*q) == p:
            assert probe(q,p) == "?"
        if probe(q,p) != "?":
            assert all(probe(q,j) == probe(q,p) for j in range(1,p))
        for equal in (False,True):
            for default,swap in product("AB", (0,1)):
                assert trial(q,default,swap,p,True,equal) == (swap,default,6)
""")


def test_balanced_order_witness_and_reset():
    check("""
f = (0,0,1,2,3,5,5)
u,v = "AAABBB", "BBAAAB"
assert Counter(u) == Counter(v) and u[-1] == v[-1]
assert [path(f,w)[1] for w in (u,v)] == [18,18]
for w, expected in [(u,'A'), (v,'B')]:
    q = path(f,w)[0][-1]
    assert probe(q,3) == expected and probe(3,3) == '?'
    assert probe(q,3,True) == '?'
""")


def test_reject_unaffordable_toll():
    check("""
for p in (0,7):
    try:
        trial(3,"A",0,p)
    except ValueError:
        pass
    else:
        raise AssertionError("invalid price")
""")
