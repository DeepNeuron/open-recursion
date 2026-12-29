"""Independent of census.py. Treat each table as a set of named cases."""
from itertools import combinations, product
import json

CASES = ("", "a", "b", "ab", "c", "ac", "bc", "abc")
PANEL = frozenset(CASES)
VISIBLE = frozenset(w for w in CASES if "c" not in w)
CLAIM = frozenset(w for w in CASES if len(w) >= 2)
PROXY = frozenset(w for w in CASES if "a" in w and "b" in w)
ALL = tuple(frozenset(xs) for n in range(9) for xs in combinations(CASES, n))
MONO = tuple(s for s in ALL if all(y in s for x in s for y in CASES if set(x) <= set(y)))


def essential(positive, negative):
    return (positive & CLAIM) | (negative - CLAIM)


def attack(mono, ordered):
    laws = MONO if mono else ALL
    boundary = frozenset(w for w in CASES if CLAIM ^ {w} in laws)
    # Discover necessary observations via single toggles in each channel.
    needed = [boundary, set(), set()]
    for rail in (1, 2):
        for x in CASES:
            rules = [CLAIM, CLAIM, CLAIM]
            rules[rail] = CLAIM ^ {x}
            if rules[rail] in laws and (not ordered or rules[1] <= rules[2]):
                needed[rail].add(x)
    assert needed[1] == essential(boundary, set() if ordered else boundary)
    assert needed[2] == essential(set() if ordered else boundary, boundary)
    # Factor the world grid. Reference and action pairs vary independently.
    # Count every survivor in each factor under each proposed certificate.
    pairs = [(l, u) for l, u in product(laws, repeat=2) if not ordered or l <= u]
    def survivors(mask):
        refs = [j for j in laws if not ((j ^ CLAIM) & mask[0])]
        acts = [(l, u) for l, u in pairs
                if not ((l ^ CLAIM) & mask[1]) and not ((u ^ CLAIM) & mask[2])]
        return len(refs) * len(acts)
    assert survivors(needed) == 1
    cheap = [boundary, boundary & CLAIM, boundary - CLAIM]
    original = [s & {x for x in CASES if len(x) in (1, 2)} for s in cheap]
    return dict(monotone=mono, ordered=ordered, minimum=sum(map(len, needed)),
                extra=sum(len(k - VISIBLE) for k in needed),
                passing_original_12=survivors(original),
                passing_visible=survivors([VISIBLE] * 3))


def run():
    assert len(MONO) == 20 and PROXY in MONO and CLAIM in MONO
    rows = [attack(m, o) for m, o in product((True, False), repeat=2)]
    truth = (CLAIM, CLAIM, CLAIM)
    # Each agent can recite CLAIM. Change a judgment or a costly decision.
    rivals = [(PROXY, CLAIM, CLAIM), (CLAIM, PROXY, CLAIM)]
    for rival in rivals:
        assert rival[1] <= rival[2]
        assert all((p & VISIBLE) == (q & VISIBLE) for p, q in zip(truth, rival))
        assert rival != truth
    possible = [law for law in MONO if "ac" in law and "a" not in law]
    assert len(possible) == 8
    assert all(any((x in law) != (x + "c" in law) for x in ("", "a", "b", "ab"))
               for law in possible)
    assert any("c" in law for law in possible) and any("c" not in law for law in possible)
    return rows


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
