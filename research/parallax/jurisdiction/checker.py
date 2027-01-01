"""Offline jurisdiction discovery under declared observation prerequisites."""
from argparse import ArgumentParser
from itertools import combinations
import json
from pathlib import Path

CASES = Path(__file__).with_name("cases.json")


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError(f"duplicate key {key!r}")
        obj[key] = value
    return obj


def _names(items):
    if not isinstance(items, list) or not all(isinstance(x, str) and x.strip() for x in items):
        raise ValueError("expected a list of nonblank names")
    if len(set(items)) != len(items):
        raise ValueError("duplicate name")
    return frozenset(items)


def _subsets(items):
    for n in range(len(items) + 1):
        yield from combinations(items, n)


class Model:
    """Each world declares the contexts where the fixed inference rule fails."""

    def __init__(self, contexts, worlds, probes, external):
        self.contexts = _names(contexts)
        if not self.contexts or not worlds:
            raise ValueError("a model needs contexts and at least one possible world")
        self.bad = _unique((w, _names(failures)) for w, failures in worlds)
        self.worlds = _names(list(self.bad))
        self.probes = _unique((p, (_names(needs), _names(yes))) for p, needs, yes in probes)
        self.external = _unique((p, _names(yes)) for p, yes in external)
        _names(list(self.probes) + list(self.external))
        if any(not failures <= self.contexts for failures in self.bad.values()):
            raise ValueError("unknown failure context")
        if any(not needs <= self.contexts for needs, _ in self.probes.values()):
            raise ValueError("unknown prerequisite")
        signals = [yes for _, yes in self.probes.values()] + list(self.external.values())
        if any(not yes <= self.worlds for yes in signals):
            raise ValueError("unknown world in response table")

    def boundary(self, live):
        """Partition contexts by agreement across a nonempty set of survivors."""
        if not live or not live <= self.worlds:
            raise ValueError("invalid candidate set")
        possible = set().union(*(self.bad[w] for w in live))
        certain = self.contexts.intersection(*(self.bad[w] for w in live))
        return {"inside": sorted(self.contexts - possible), "outside": sorted(certain),
                "unresolved": sorted(possible - certain)}

    def explain(self, live, probes):
        """A blocked probe gets a failed prerequisite, never a hypothetical answer."""
        reasons = {}
        for p, (needs, yes) in probes.items():
            blocked = next(((w, min(needs & self.bad[w])) for w in sorted(live)
                            if needs & self.bad[w]), None)
            if blocked is not None:
                reasons[p] = {"blocked_in": blocked[0], "requires": blocked[1]}
            elif live <= yes or not live & yes:
                reasons[p] = {"constant": live <= yes}
        return reasons

    def plan(self, extra=()):
        """Use any justified split. The first split need not minimize cost."""
        probes = dict(self.probes)
        for name in extra:
            probes[name] = (frozenset(), self.external[name])

        def visit(live):
            boundary = self.boundary(live)
            node = {"worlds": sorted(live), **boundary}
            if not boundary["unresolved"]:
                return dict(node, exact=True)
            reasons = self.explain(live, probes)
            for name, (_, yes) in probes.items():
                if name not in reasons:
                    left, right = visit(live - yes), visit(live & yes)
                    return dict(node, probe=name, no=left, yes=right,
                                exact=left["exact"] and right["exact"])
            return dict(node, exact=False, obstruction=reasons)

        return visit(self.worlds)

    def minimal_obstructions(self):
        """Inclusion-minimal ambiguous sets on which every usable probe is constant."""
        found = []
        for subset in _subsets(sorted(self.worlds)):
            live = frozenset(subset)
            if len(live) < 2 or any(smaller <= live for smaller in found):
                continue
            if self.boundary(live)["unresolved"] and len(self.explain(live, self.probes)) == len(self.probes):
                found.append(live)
        return found

    def audit(self):
        """Exhaustive small-model search. External probes have no prerequisites."""
        traps = self.minimal_obstructions()
        repairs = []
        for names in _subsets(sorted(self.external)):
            if repairs and len(names) > len(repairs[0]):
                break
            if all(any(t & self.external[p] and t - self.external[p] for p in names) for t in traps):
                repairs.append(list(names))
        return {"base": self.plan(), "minimal_obstructions": [sorted(t) for t in traps],
                "minimum_external_sets": repairs,
                "example_plan": self.plan(repairs[0]) if repairs else None}


def load(path=CASES):
    rows = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=_unique)
    return _unique((row["id"], row) for row in rows)


def model(row):
    return Model(row["contexts"], row["worlds"], row["probes"], row["external"])


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("path", nargs="?", type=Path, default=CASES)
    args = parser.parse_args()
    rows = load(args.path)
    reports = {key: model(row).audit() for key, row in rows.items()}
    print(json.dumps(reports, indent=2))
    for key, report in reports.items():
        row = rows[key]
        for field in ("minimal_obstructions", "minimum_external_sets"):
            if field in row and report[field] != row[field]:
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
