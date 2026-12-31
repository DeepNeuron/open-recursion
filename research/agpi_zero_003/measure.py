"""Score the registered synthetic channel. No weights or network access."""
import csv
import hashlib
import json
from collections import Counter
from functools import lru_cache
from pathlib import Path

from protocol import A, B, BLOCKS, CLEAN, propose

ROOT = Path(__file__).resolve().parent
CSV = ROOT.parent / "agpi_zero_002" / "frozen.csv"
SHA = "fdd504e613016bd1897108ea282718c6e4b3d115e32adcc81b9e04c98ab9aa76"


def corpus():
    raw = CSV.read_bytes()
    if hashlib.sha256(raw).hexdigest() != SHA:
        raise ValueError("frozen corpus changed")
    return [row[3] for row in csv.reader(raw.decode().splitlines()[1:])]


def reference():
    lookup = {}
    h = 0
    for i in range(32):
        p = ((A >> i) & 1)*2 + ((B >> i) & 1)
        z = ((A+B) >> i) & 1
        lookup[4*h+p] = z
        h = 2*p+z
    return "".join(str(lookup[k]) for k in range(32))


GOLD = reference()


@lru_cache(maxsize=32768)
def correct(t):
    mask = 0
    for x in range(8):
        for y in range(8):
            h = output = 0
            for i in range(4):
                p = 2*((x >> i) & 1) + ((y >> i) & 1)
                z = int(t[4*h+p])
                h = 2*p+z
                output |= z << i
            if output == x+y:
                mask |= 1 << (8*x+y)
    return mask


def trial(t, mode, faults):
    queries = []

    def ask(length, word):
        queries.append((length, word))
        return (word == (A+B) % (1 << length)) != (len(queries) in faults)

    result = propose(t, mode, ask)
    if result.calls != len(queries) or len(result.accepted) != 32:
        raise ValueError("incomplete transcript")
    wrong = local_loss = sum_loss = 0
    for k, b in result.accepted:
        new = str(b)
        wrong += int(new != GOLD[k])
        if new != t[k]:
            u = t[:k]+new+t[k+1:]
            local_loss |= int(t[k] == GOLD[k])
            sum_loss |= int(bool(correct(t) & ~correct(u)))
            t = u
    return [int(t == GOLD), wrong, local_loss, sum_loss, result.calls, result.rejected or 0]


def summarize(records, weights):
    out = {}
    for mode in CLEAN:
        rows = [(v, weights[t]) for t, data in records.items() for v in data[mode]]
        out[mode] = dict(
            cases=sum(w for v, w in rows),
            exact=sum(v[0]*w for v, w in rows),
            any_wrong=sum(w for v, w in rows if v[1]),
            wrong_writes=sum(v[1]*w for v, w in rows),
            lost_key=sum(v[2]*w for v, w in rows),
            lost_sum=sum(v[3]*w for v, w in rows),
            calls={n: sum(w for v, w in rows if v[4] == n)
                   for n in sorted({v[4] for v, w in rows})})
    return out


def optimum():
    # Independent of the proposed partition. Search all block counts and
    # positive next lengths. Keep minimum peak overhead for each state.
    @lru_cache(None)
    def best(n, j, left):
        if left == 1:
            return j+n
        return min(max(j+b, best(n-b, j+1, left-1)) for b in range(1, n-left+2))
    return min((32+best(32, 1, m), 32+m) for m in range(1, 33))


def measure():
    rows = corpus()
    records = {}
    for t in sorted(set(rows)):
        records[t] = {mode: [trial(t, mode, () if slot == 0 else (slot,))
                             for slot in range(n+1)] for mode, n in CLEAN.items()}
    return dict(blocks=BLOCKS, optimum=optimum(), fits=summarize(records, Counter(rows)),
                distinct=summarize(records, dict.fromkeys(records, 1)),
                two_fault=trial(GOLD, "blocks", (37, 38)), records=records)


if __name__ == "__main__":
    print(json.dumps(measure(), sort_keys=True, separators=(",", ":")))
