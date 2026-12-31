"""Post-hoc examples for a separate mathematical consequence of full-turn counting."""
from research.sovereign_012.instrument import MENU, count, pairs


def test_companion():
    for n in MENU['lengths']:
        for a,b in pairs(n):
            assert a.count('1') == b.count('1')
            for j in range(1,n):
                base = count(a,(0,j))
                assert base == count(b,(0,j))
                x,y = [[count(w,(0,j,k)) for k in range(n)] for w in (a,b)]
                assert sum(x) == sum(y) == base*a.count('1')
                assert x[0] == x[j] == y[0] == y[j] == base
                if x != y:
                    assert any(i>k for i,k in zip(x,y))
                    assert any(i<k for i,k in zip(x,y))
