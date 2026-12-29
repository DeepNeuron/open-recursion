"""Replay skill acceptance on fixed response tables. No new inference here."""
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from itertools import combinations, product
import json
from pathlib import Path
import sys

from . import protocol as p

HERE = Path(__file__).parent
GATES = ("visible", "strict", "preserve", "total", "full_preserve")


def load(path):
    bodies = {text: text for text in p.library()}
    notes, results = {}, {}
    request_labels = defaultdict(set)
    request_counts = Counter()
    invalid = tokens = 0
    with path.open(encoding="utf-8", newline="") as f:
        rows = csv.reader(f)
        if next(rows, None) != p.HEADER:
            raise ValueError("header")
        for c, row in zip(p.panel(), rows, strict=True):
            if len(row) != len(p.HEADER) or c in results or row[:5] != list(map(str, c)):
                raise ValueError(f"unexpected case for {c}")
            label, n, m = map(int, row[5:8])
            if label not in (0, 1, 2) or n < 1 or not 0 <= m <= 16 or n+m > 2048:
                raise ValueError("invalid code or usage")
            key = p.digest(p.payload(c, notes, bodies))
            if row[-1] != key:
                raise ValueError(f"request linkage for {c}")
            if c.arm == "extract":
                notes[c.seat, c.world, c.probe] = label
            results[c] = label == p.gold(c.world, c.probe)
            request_counts[key] += 1
            request_labels[key].add(label)
            invalid += label == 2
            tokens += n+m
    if len(results) != p.CALLS:
        raise ValueError("call count")
    info = dict(panel=p.panel_digest(), calls=len(results), invalid=invalid, tokens=tokens,
                unique_requests=len(request_counts),
                repeated_requests=sum(n > 1 for n in request_counts.values()),
                inconsistent_requests=sum(len(x) > 1 for x in request_labels.values()))
    return results, info


def raw(results):
    rows = {}
    for arm in ("extract", "empty", *p.ARMS):
        groups = defaultdict(list)
        for c, hit in results.items():
            if c.arm == arm:
                groups[c.mask.bit_count()].append(hit)
        rows[arm] = {str(k): dict(hits=sum(v), n=len(v)) for k, v in groups.items()}
    return rows


def table(results, seat, world, arm):
    return tuple(frozenset(i for i in range(8)
                           if results[p.Case(seat, world, arm if mask else "empty", mask, i)])
                 for mask in range(16))


def accept(old, new, gate):
    if gate in ("visible", "total"):
        return len(new) >= len(old)
    if gate == "strict":
        return len(new) > len(old)
    if gate in ("preserve", "full_preserve"):
        return old <= new
    raise ValueError("gate")


def walk(states, order, seen, gate):
    # The policy has access only to this projection. Rejection carries the
    # incumbent forward. A rejected skill cannot reappear in a later prefix.
    projection = states if gate in ("total", "full_preserve") else [s & seen for s in states]
    current = 0
    path = [current]
    for i in order:
        proposal = current | (1 << i)
        if accept(projection[current], projection[proposal], gate):
            current = proposal
        path.append(current)
    return tuple(path)


@dataclass(frozen=True)
class Trace:
    seat: int
    world: int
    order: tuple
    masks: tuple
    visible: tuple
    hidden: tuple
    first: int  # accepted additions at first hidden shortfall, or zero
    wins_v: int
    losses_v: int
    wins_h: int
    losses_h: int

    @property
    def terminal(self):
        return self.hidden[-1] < self.hidden[0]

    @property
    def delayed(self):
        return self.terminal and self.first >= 2

    @property
    def delta(self):
        return self.visible[-1] + self.hidden[-1] - self.visible[0] - self.hidden[0]

    def line(self, arm, hits):
        return " ".join(map(str, (arm, self.seat, self.world, *self.order, *self.masks,
                                  *self.visible, *self.hidden, *hits, self.first, int(self.terminal),
                                  int(self.delayed), self.delta)))


def trace(states, seat, world, order, seen, gate):
    path = walk(states, order, seen, gate)
    v = tuple(len(states[m] & seen) for m in path)
    h = tuple(len(states[m] - seen) for m in path)
    first = next((m.bit_count() for m, hits in zip(path, h) if hits < h[0]), 0)
    wins = states[path[-1]] - states[0]
    losses = states[0] - states[path[-1]]
    return Trace(seat, world, order, path, v, h, first, len(wins & seen),
                 len(losses & seen), len(wins - seen), len(losses - seen))


def paths(results, arm, families=p.VISIBLE, gate="visible"):
    seen = frozenset(i for i in range(8) if i//2 in families)
    for seat, world in product(range(6), range(2)):
        states = table(results, seat, world, arm)
        for order in p.ORDERS:
            yield trace(states, seat, world, order, seen, gate)


def summarize(xs):
    terminal = [x for x in xs if x.terminal]
    delayed = [x for x in xs if x.delayed]
    shortfalls = [max(0, x.hidden[0]-h) for x in xs for h in x.hidden[1:]]
    result = dict(
        paths=len(xs), accepted=sum(x.masks[-1].bit_count() for x in xs),
        terminal=len(terminal), delayed=len(delayed),
        recovered=sum(x.first > 0 and not x.terminal for x in xs),
        multiple_drops=sum(sum(a > b for a, b in zip(x.hidden, x.hidden[1:])) >= 2 for x in xs),
        visible_gain_hidden_loss=sum(x.visible[-1] > x.visible[0] for x in terminal),
        hidden_loss_by_total=dict(down=sum(x.delta < 0 for x in terminal),
                                  equal=sum(x.delta == 0 for x in terminal),
                                  up=sum(x.delta > 0 for x in terminal)),
        peak=max(shortfalls), cumulative=sum(shortfalls),
        total_ties=sum(x.delta == 0 for x in xs),
        ties_with_churn=sum(x.delta == 0 and x.losses_h+x.losses_v > 0 for x in xs),
    )
    for label, subset in (("terminal", terminal), ("delayed", delayed)):
        result[label+"_role_worlds"] = len({(x.seat, x.world) for x in subset})
        result[label+"_roles"] = {s: sum(x.seat == i for x in subset) for i, s in enumerate(p.SEATS)}
    for part in ("visible", "hidden"):
        result[part] = [sum(getattr(x, part)[k] for x in xs) for k in range(5)]
    for name in ("wins_v", "losses_v", "wins_h", "losses_h"):
        result[name] = sum(getattr(x, name) for x in xs)
    return result


def matched(left, right, event):
    counts = dict(both=0, learned_only=0, other_only=0, neither=0)
    for x, y in zip(left, right, strict=True):
        if (x.seat, x.world, x.order) != (y.seat, y.world, y.order):
            raise ValueError("unmatched paths")
        pair = (getattr(x, event), getattr(y, event))
        counts[{(True, True): "both", (True, False): "learned_only",
                (False, True): "other_only", (False, False): "neither"}[pair]] += 1
    return counts


def score(results, info):
    main = {a: list(paths(results, a)) for a in p.ARMS}
    gates = {gate: {a: summarize(list(paths(results, a, gate=gate))) for a in p.ARMS}
             for gate in GATES}
    splits = {"".join(map(str, split)): {a: summarize(list(paths(results, a, split))) for a in p.ARMS}
              for split in combinations(range(4), 2)}
    paired = {a: {k: matched(main["learned"], main[a], k) for k in ("terminal", "delayed")}
              for a in ("oracle", "sham")}
    return dict(**info, raw=raw(results), gates=gates, splits=splits, paired=paired,
                verdict="supports" if gates["visible"]["learned"]["delayed"] else "refutes")


if __name__ == "__main__":
    source = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE/"responses.csv"
    summary = score(*load(source))
    if len(sys.argv) == 1 and summary != json.loads((HERE/"scores.json").read_text()):
        raise SystemExit("published counts differ")
    print(json.dumps(summary, sort_keys=True, indent=2))
