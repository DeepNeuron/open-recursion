"""Same-author cross-check. No imports from the scorer or proposer."""
import csv
import json
from collections import Counter
from functools import lru_cache
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PAIRS = tuple(product(range(8), repeat=2))
INPUTS = list(zip(f"{93378399:032b}"[::-1], f"{840665463:032b}"[::-1]))
TARGET = f"{934043862:032b}"[::-1]
GOLD = "".join(str((i & 1) ^ ((i >> 1) & 1) ^ int(i//4 in (2,4,6,7))) for i in range(32))
ENDS = [8,15,21,26,30,32]


@lru_cache(maxsize=32768)
def successes(t):
    ok = set()
    for a, b in PAIRS:
        h = "000"
        for x, y, z in zip(*(f"{v:04b}"[::-1] for v in (a, b, a+b))):
            if t[int(h+x+y, 2)] != z:
                break
            h = x+y+z
        else:
            ok.add((a, b))
    return ok


def replay(start, mode, corrupt):
    # An output is a string written in time order. Compute the full transcript
    # before scoring changes. On a rejection, trim back to the last checkpoint.
    word, keys, calls = "", [], 0
    last = rejected = 0
    while len(word) < 32:
        i = len(word)
        h = "".join(INPUTS[i-1])+word[i-1] if i else "000"
        key = int(h+"".join(INPUTS[i]), 2)
        guess = start[key]
        right = word+guess == TARGET[:i+1]
        replies = []
        for _ in range(3 if mode == "vote" else 1):
            calls += 1
            replies.append(right ^ (calls in corrupt))
        word += guess if replies.count(True) > len(replies)//2 else str(1-int(guess))
        keys.append(key)
        if mode == "blocks" and not rejected and len(word) in ENDS:
            calls += 1
            if (word == TARGET[:len(word)]) ^ (calls in corrupt):
                last = len(word)
            else:
                rejected = ENDS.index(len(word))+1
                word, keys = word[:last], keys[:last]
    current = start
    wrong, lost, broken = 0, False, False
    for k, z in zip(keys, word, strict=True):
        after = current[:k]+z+current[k+1:]
        wrong += z != GOLD[k]
        lost |= current[k] == GOLD[k] != z
        if after != current:
            broken |= not successes(current).issubset(successes(after))
        current = after
    if corrupt == {37, 38}:
        assert current == "1" + GOLD[1:]
        assert len(successes(current)) == 41
        h = output = 0
        for i in range(4):
            h = int(current[4*h])  # Both input bits are zero.
            output += h << i
        assert output == 5
    return [int(current == GOLD), wrong, int(lost), int(broken), calls, rejected]


def verify():
    if not __debug__:
        raise RuntimeError("enable assertions")
    d = json.loads((ROOT / "report.json").read_text())
    with (ROOT.parent / "agpi_zero_002" / "frozen.csv").open() as f:
        inputs = [r["table"] for r in csv.DictReader(f)]
    assert len(inputs) == 152 and len(set(inputs)) == 107
    assert set(d["records"]) == set(inputs)
    assert d["blocks"] == [8,7,6,5,4,2]
    assert d["two_fault"] == replay(GOLD, "blocks", {37,38}) == [0,1,1,1,38,0]
    for mode, clean in (("direct",32), ("vote",96), ("blocks",38)):
        for t in set(inputs):
            rows = d["records"][t][mode]
            assert len(rows) == clean+1
            for pos, row in enumerate(rows):
                assert replay(t, mode, {pos}) == row
        for name, panel in (("fits",inputs), ("distinct",set(inputs))):
            v = [r for t in panel for r in d["records"][t][mode]]
            exact, wrong, local, sums, calls, _ = zip(*v)
            assert d[name][mode] == dict(cases=len(v), exact=sum(exact),
                any_wrong=len(v)-wrong.count(0), wrong_writes=sum(wrong),
                lost_key=sum(local), lost_sum=sum(sums), calls=dict(Counter(map(str,calls))))
    # If the extra budget is r, block j can have at most r-j bits.
    costs = [(32+r, 32+m) for r in range(1,34) for m in range(1,r)
             if sum(r-j for j in range(1,m+1)) >= 32]
    assert list(min(costs)) == d["optimum"] == [41,38]
    print("Verified all 18,083 distinct-table scenarios, both summaries and two-fault control.")


if __name__ == "__main__":
    verify()
