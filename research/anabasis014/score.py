"""After freeze. Enumerate future reviewers independently of the encoder."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import json

if __package__:
    from . import keep
else:
    import keep


def families(n):
    # Truth tables are integers. Bit x is the response to clamp x.
    # Adjacent cube edges suffice to check monotonicity.
    edges = [(x, x + (1 << i)) for x in range(1 << n)
             for i in range(n) if not (x >> i) & 1]
    all_words = range(0, 1 << (1 << n), 2)
    monotone = [w for w in all_words if all(
        (w >> x & 1) <= (w >> y & 1) for x, y in edges)]
    parity = [sum((((d & x).bit_count() % 2) << x) for x in range(1 << n))
              for d in range(1 << n)]
    return monotone, parity, all_words


@lru_cache(None)
def reviewers(n):
    out = []
    for words in families(n)[:2]:
        out.append({(x, bit): sum(1 << i for i, w in enumerate(words) if (w >> x & 1) == bit)
                    for x in range(1 << n) for bit in (0, 1)})
    return out


def support(n, rows):
    masks = []
    for index in reviewers(n):
        active = index[0, 0]
        for row in rows:
            active &= index[row]
        masks.append(active)
    return tuple(masks)


def unrestricted(rows):
    return frozenset(w for w in range(0, 256, 2) if all(w >> x & 1 == b for x, b in rows))


def oracle(rows, full):
    best = [len(rows)]*3
    for size in range(len(rows)+1):
        for part in combinations(rows, size):
            a, b = support(3, part)
            for j, ok in enumerate((a == full[0], b == full[1], (a, b) == full)):
                if ok:
                    best[j] = min(size, best[j])
    return best


def audit():
    keys = [set() for _ in range(3)]
    counts, costs, bad, premium = Counter(), Counter(), [], []
    for rows in keep.panel():
        counts["screened"] += 1
        full = support(3, rows)
        try:
            kept = keep.keep(rows)
        except ValueError:
            if all(full):
                bad.append(["rejected", rows])
            continue
        if not all(full):
            bad.append(["invalid", rows])
            continue
        counts["admitted"] += 1
        counts["raw_rows"] += len(rows)
        counts["kept_rows"] += len(kept)
        costs[len(kept)] += 1
        for states, key in zip(keys, (*full, full), strict=True):
            states.add(key)
        m, p, joint = oracle(rows, full)
        counts["monotone_rows"] += m
        counts["parity_rows"] += p
        counts["joint_rows"] += joint
        if not (set(kept) <= set(rows) and support(3, kept) == full and len(kept) == joint):
            bad.append(["retention", rows, kept, m, p, joint])
        if joint > max(m, p):
            premium.append(dict(rows=rows, cost=[m, p, joint]))
        for name, alternative in (("boundary", keep.boundary(rows)),
                                  ("basis", keep.extend(rows)),
                                  ("prefix", rows[:len(kept)])):
            counts[name+"_loss"] += support(3, alternative) != full
        counts["compressed"] += len(kept) < len(rows)
        lost = unrestricted(rows) != unrestricted(kept)
        counts["unrestricted_loss"] += lost
        if lost != (len(kept) < len(rows)):
            bad.append(["unrestricted", rows])
    return dict(counts=dict(counts), sizes=dict(costs), classes=[len(k) for k in keys],
                strict_premiums=len(premium), witness=min(premium, key=lambda a: len(a["rows"]),
                                                           default=None), failures=bad)


def transfer():
    counts, bad = Counter(), []
    for k in range(6):
        for slots in combinations(range(1, 16), k):
            for source in (0, 1, 2, 4, 8):
                rows = tuple((x, int(bool(source & x))) for x in slots)
                kept = keep.keep(rows)
                counts["cases"] += 1
                counts["raw_rows"] += k
                counts["kept_rows"] += len(kept)
                counts["compressed"] += len(kept) < k
                if support(4, rows) != support(4, kept):
                    bad.append([rows, kept])
    return dict(counts=dict(counts), failures=bad)


def past():
    # 012 is part of main. Evaluate both of 013's languages from the
    # active masks. The optional bridge also runs the original 013 reader.
    from research.anabasis012 import simulator
    for world in simulator.worlds():
        rows = []
        for i in range(3):
            on = simulator.pulse(world, i)
            rows.append((sum(1 << j for j in on | {i} if j < 3), int(3 in on)))
        yield tuple(sorted(rows)), sum(1 << j for j in simulator.truth(world))


def old_review(rows, parity):
    return {d for d in range(8) if all(
        ((d & x).bit_count() % 2 if parity else int(bool(d & x))) == b for x, b in rows)}


def ancestry():
    counts, bad = Counter(), []
    for rows, truth in past():
        kept = keep.keep(rows)
        counts["cases"] += 1
        counts["raw_rows"] += len(rows)
        counts["kept_rows"] += len(kept)
        counts["compressed"] += len(kept) < len(rows)
        old = old_review(rows, False) & {0, 1, 2, 4}
        revised = old_review(kept, False)
        if len(old) == 1 and truth not in old:
            counts["wrong_before"] += 1
            counts["reopened"] += old < revised and truth in revised
        if support(3, rows) != support(3, kept) or any(
                old_review(rows, p) != old_review(kept, p) for p in (True, False)):
            bad.append([rows, truth])
    return dict(counts=dict(counts), failures=bad)


def run():
    if keep.commitment() != Path(__file__).with_name("frozen.sha256").read_text().strip():
        raise ValueError("selection changed")
    return dict(panel=audit(), four=transfer(), ancestry=ancestry())


if __name__ == "__main__":
    print(json.dumps(run(), indent=2, sort_keys=True))
