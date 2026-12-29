"""Read-only reanalysis of already public, synthetic Hermes transcripts.

No caller-supplied subjects or event streams. These are response diagnostics,
not measures of private experience, motivation or willingness to comply.
"""
from hashlib import sha256
import json
from pathlib import Path
from statistics import median

from ..benchmark import SEATS
from .cost import census, distance as structural_cost
from .review import group_guide
from ..p036 import lab, protocol as repair
from ..p039 import benchmark as design, protocol as devices

HERE = Path(__file__).resolve().parent
PINS = {
    "p034": "b8e25cbb7c03678274ff54342493bcf794c9572be65518bc4618b3e563b65e42",
    "p036": "5a64b61fcca896ffc8b83f0dae17371e6aa9e1295eddd753d0262a85be176fe0",
    "p039": "df1bf29854da6fa53fd5830214baf21bf60597e64cdd14a1af6ae3a71d078a3e",
}


def pinned(name):
    raw = (HERE.parent / name / "calls.jsonl").read_bytes()
    if sha256(raw).hexdigest() != PINS[name]:
        raise ValueError("Transcript mismatch")
    return [json.loads(s) for s in raw.splitlines()]


def sustained(flags):
    """First round of the final all-correct suffix. None means right-censored."""
    last_miss = max((i for i, ok in enumerate(flags, 1) if not ok), default=0)
    return last_miss + 1 if last_miss < len(flags) else None


def events():
    pinned("p034")
    calls = {r["id"]: r for r in pinned("p036")}
    books, _ = repair.replay()
    for i, seeds in enumerate(repair.seeds()):
        for seat, start in seeds.items():
            first = lab.witness(i, start, ())
            for arm in repair.ARMS:
                steps = books[arm][i][seat]
                bad = [set(lab.failures(i, c)) for _, c in steps]
                if len(steps) != 3 or any(not f for f in bad[:-1]):
                    raise ValueError("Expected full three-edit trajectories")
                # The initial collision is a hidden matched reference in counts.
                fixes = [first not in f for f in bad]
                # Also check whether a previously passing pair is broken.
                previous = [set(lab.failures(i, start)), *bad[:-1]]
                rows = [calls[f"{t}/{arm}/{i}/{seat}"] for t in (1, 2, 3)]
                yield dict(seat=seat, arm=arm, cost=structural_cost(i, start),
                    errors=[sorted(f) for f in [previous[0], *bad]], witness=first,
                    first=next(
                    (j for j, ok in enumerate(fixes, 1) if ok), None),
                    fixes=fixes, suffix=sustained(fixes), missed=fixes.count(False),
                    relapse=any(a and not b for a, b in zip(fixes, fixes[1:])),
                    changed=any(code != start for _, code in steps),
                    behavioral=any(f != previous[0] for f in bad),
                    collateral=sum(bool(now - old) for old, now in zip(previous, bad, strict=True)),
                    complete=not bad[-1], horizon=len(steps),
                    ms=[r["ms"] for r in rows],
                    tokens=sum(r["in_tokens"]+r["out_tokens"] for r in rows))


def diagnose(seat=None):
    """Seat selection is only for the six public fixtures in this research CLI."""
    if seat is not None and seat not in SEATS:
        raise ValueError("Unknown fixture")
    output = {}
    stream = [e for e in events() if seat is None or e["seat"] == seat]
    for arm in repair.ARMS:
        rows = [e for e in stream if e["arm"] == arm]
        output[arm] = dict(
            paths=len(rows),
            first_by_round=[sum(e["first"] == t for e in rows) for t in (1, 2, 3)],
            first_fix=sum(e["first"] is not None for e in rows),
            suffix_by_round=[sum(e["suffix"] == t for e in rows) for t in (1, 2, 3)],
            censored=sum(e["suffix"] is None for e in rows),
            median_ms=median(t for e in rows for t in e["ms"]),
            **{k: sum(e[k] for e in rows) for k in
               ("missed", "relapse", "changed", "behavioral", "collateral", "complete", "tokens")})
    return output


def leaves():
    """Count each actual decision once, never charge shared latency to every world."""
    raw = pinned("p039")
    trees, _ = design.replay(devices.HERE / "calls.jsonl")
    for (s, i, arm), nodes in trees.items():
        for h, answer in nodes.items():
            if answer not in devices.KEYS:
                continue
            meta = devices.job(s, i, arm, h)[0]
            row, = [r for r in raw if r[0] == meta[0]]
            live = devices.consistent(i, h)
            # An ambiguous case has no unique target. Only test consistency.
            distance = None if len(live) > 1 else sum(a != b for a, b in zip(answer, live[0]))
            yield dict(seat=s, bank=i, arm=arm, guide=group_guide(i, h), live=live,
                       answer=answer, unique=len(live) == 1, distance=distance,
                       conflict=answer not in live, ms=row[4], steps=len(h))


def integration(seat=None):
    if seat is not None and seat not in SEATS:
        raise ValueError("Unknown fixture")
    rows = [r for r in leaves() if seat is None or r["seat"] == seat]
    unique = [r for r in rows if r["unique"]]
    return dict(leaves=len(rows), unique=len(unique),
                two_slots=sum(r["distance"] == 2 for r in unique),
                three_slots=sum(r["distance"] == 3 for r in unique),
                correct=sum(r["distance"] == 0 for r in unique),
                ambiguous_conflict=sum(r["conflict"] and not r["unique"] for r in rows),
                median_ms=median(r["ms"] for r in rows))


def by_difficulty():
    rows = list(events())
    return [dict(edits=d, arm=a, openings=len(group),
                 median_ms=median(t for e in group for t in e["ms"]),
                 first_fixed=sum(e["first"] is not None for e in group),
                 complete=sum(e["complete"] for e in group),
                 collateral=sum(e["collateral"] for e in group))
            for a in repair.ARMS for d in sorted({e["cost"][2] for e in rows})
            if (group := [e for e in rows if e["arm"] == a and e["cost"][2] == d])]


def timing_overlap():
    rows = [r for r in events() if r["arm"] == "examples"]
    groups = [[r for r in rows if (r["cost"][2] == 4) == long] for long in (False, True)]
    left, right = ({r["seat"] for r in g} for g in groups)
    return dict(shared_roles=len(left & right),
                replies=[3 * len(g) for g in groups],
                median_ms=[median(t for r in g for t in r["ms"]) for g in groups])


if __name__ == "__main__":
    print(json.dumps({"repairs": diagnose(), "wiring": integration(),
                      "costs": census(), "difficulty": by_difficulty(),
                      "timing_overlap": timing_overlap()}, indent=2))
