"""Same author, separate set-based reconstruction. No experiment imports."""
import json
from itertools import combinations, product
from pathlib import Path


def groups(n):
    if not n:
        yield ()
        return
    for parts in groups(n-1):
        yield parts + (frozenset([n-1]),)
        for i, block in enumerate(parts):
            yield parts[:i] + (block | {n-1},) + parts[i+1:]


def check_source(s):
    words = []
    for chars in product("01", repeat=4):
        w = "".join(chars)
        asked = ("0", "00", "000", "0000", "0001", "0001")
        if sum(w.startswith(q) != b for q, b in zip(asked, (1,1,1,0,1,0))) <= 2:
            words.append(w)
    assert s["words"] == words
    assert s["actions"] == [0,1,0,1]
    for i, (r, bits, bad) in enumerate(zip(s["trials"], ("0012","0102"), (["0000"],[]))):
        assert r == dict(chosen=i == 0, readings=bits, histogram=[1,1,2],
                         mistakes=bad, predictions=[1-i,1,0,1])
    assert s["masks"] == [4] and s["extended_masks"] == list(range(64,80))
    assert s["failure_alone"] == [m for m in range(16) if m % 8 != 0]
    assert s["success_alone"] == [0,4]


def check_panel(row, a):
    assert row["actions"] == list(a)
    n = len(a)
    opts = []
    for blocks in groups(n):
        out = [None]*n
        collision = duplicate = restricted = False
        for block in blocks:
            labels = [a[i] for i in block]
            vote = max(set(labels), key=lambda v: (labels.count(v), v))
            for i in block:
                out[i] = vote
            collision |= len(set(labels)) > 1
            duplicate |= len(set(labels)) < len(labels)
            restricted |= any(x != y and a.count(x) == a.count(y)
                              for x,y in combinations(labels,2))
        def wrong(seq):
            return {j for j, v in enumerate(seq) if a[j] != v}
        stable = wrong(out)
        out[0], out[-1] = out[-1], out[0]
        opts.append((sum(len(b)**2 for b in blocks), collision, duplicate, restricted,
                     stable, wrong(out)))
    size = len(opts)
    assert len({frozenset(b) for b in groups(n)}) == size == row["probes"]
    assert row["menus"] == size*(size-1) and row["trials"] == n*row["menus"]
    changes = neither = both = 0
    methods = ("none","histogram","history","swapped","equal_frequency","planner")
    totals = {condition: {m: [0,0,0] for m in methods} for condition in ("stable","shift")}
    for x, y in product(opts, repeat=2):
        if x is y:
            continue
        base = x if x[0] <= y[0] else y
        def prefer(i):
            return base if x[i] == y[i] else y if x[i] else x
        selection = (base,base,prefer(1),prefer(2),prefer(3),x if len(x[4]) <= len(y[4]) else y)
        changed = selection[2] is not base
        changes += changed
        if x[4] and y[4]:
            neither += 1
            both += changed
        for key, idx in (("stable",4),("shift",5)):
            for m,p in zip(methods,selection):
                v = totals[key][m]
                v[0] += len(p[idx])
                v[1] += len(base[idx]-p[idx])
                v[2] += len(p[idx]-base[idx])
    assert (changes,neither,both) == (row["changed"],row["neither"],row["changed_neither"])
    for key, results in totals.items():
        assert row[key] == {m: dict(errors=e,prevented=p,introduced=i)
                            for m,(e,p,i) in results.items()}


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    data = json.loads(Path(__file__).with_name("report.json").read_text())
    check_source(data["source"])
    for domain, actions in dict(telescope="00001",cargo="000112",switches="001122").items():
        check_panel(data["panels"][domain],tuple(map(int,actions)))
    print("Source, 84,664 ordered menus and 505,332 trials per condition verified.")
