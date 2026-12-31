"""PRE-9469. Two independent checks of continuing control, plus static counts."""
from collections import Counter
from itertools import product
import json

TRI = range(3)
LIVE = (0, 1)
DEAD = 2


def static():
    allowed = []
    for cells in product(TRI, repeat=9):
        rows = tuple(cells[i:i+3] for i in (0, 3, 6))
        if (0, 0, 0) not in rows or (1, 1, 1) not in rows or 2 not in cells:
            continue
        offer = next(i for i in TRI if 2 in rows[i])
        if len(set(rows[offer])) > 1:
            allowed.append((rows, offer))
    joint = gated = clean = 0
    for (l, u), (r, v) in product(allowed, repeat=2):
        if (l[u][v], r[v][u]) != (2, 2):
            continue
        joint += 1
        unmatched = [l[u][b] for b in TRI if b != v] + [r[v][a] for a in TRI if a != u]
        if 2 not in unmatched:
            gated += 1
            if not any(unmatched):
                clean += 1
    return dict(tables=3**9, local=len(allowed), ordered_pairs=len(allowed)**2,
                joint=joint, mutual_only=gated, clean=clean)


def survives(t, s, alive, hindsight):
    """The plan is fixed before the branch unless hindsight is enabled."""
    i = s * 6
    if hindsight:
        return all(t[i+b] in alive or t[i+b+3] in alive for b in TRI)
    return any(all(t[j+b] in alive for b in TRI) for j in (i, i+3))


def lifetime(t, hindsight=False):
    alive = LIVE
    for d in (1, 2):
        keep = tuple(s for s in alive if survives(t, s, alive, hindsight))
        if 0 not in keep:
            return d
        if keep == alive:
            return 0
        alive = keep
    return 0  # at most two strict removals


def policy(t):
    """Graph search from live stage 0. Try each stationary plan assignment."""
    for a, b in product(LIVE, repeat=2):
        queue = [0]
        for s in queue:
            if s == DEAD:
                break
            i = 6*s + 3*(a, b)[s]
            for z in t[i:i+3]:
                if z not in queue:
                    queue.append(z)
        else:
            return (a, b)
    return None


def run():
    counts = static()
    real, late = Counter(), Counter()
    disagreement = denied = total = 0
    first = None
    for t in product(TRI, repeat=12):
        total += 1
        d, h = lifetime(t), lifetime(t, True)
        real[d] += 1
        late[h] += 1
        if d and not h:
            denied += 1
        if ((d == 0) != (policy(t) is not None)) or (not d and h):
            disagreement += 1
            if first is None:
                first = t
    report = dict(static=counts, continuation_tables=total, advance=real,
                  hindsight=late, hindsight_false_positives=denied,
                  mismatches=disagreement, first_mismatch=first)
    print(json.dumps(report, indent=2, sort_keys=True))
    if ([counts[k] for k in ("local", "joint", "mutual_only", "clean")]
            != [108, 2304, 576, 36] or not denied or disagreement or total != 3**12):
        raise ValueError("registered prediction failed")


if __name__ == "__main__":
    run()
