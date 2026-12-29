"""Fixed-sample directional tests for PRE-8271's proposed companion analysis.

Provenance: ChatGPT GPT-6, requested by Deep Prasad, 2026-12-28.
Limitation origin unknown. No provider calls. No early stopping.
"""
import argparse
import json

N = 1600
SCALE = 320
STAKES = (1, 2, 4, 8)
UNIT = SCALE ** N
# The contrasts are (left, right, margin in twentieths).
CONTRASTS = (("D", "B", 1), ("D", "A", 1), ("D", "C", 0), ("C", "B", 0))


def check(wins, losses, margin):
    if any(type(x) is not int for x in (wins, losses, margin)):
        raise ValueError("use integer counts and margin")
    if wins < 0 or losses < 0 or wins + losses > N or margin not in (-1, 0, 1):
        raise ValueError("invalid counts or margin")


def numerator(wins, losses, margin):
    check(wins, losses, margin)
    ties = N - wins - losses
    return sum((SCALE + k * (20 - margin)) ** wins
               * (SCALE - k * (20 + margin)) ** losses
               * (SCALE - k * margin) ** ties for k in STAKES)


def direction(wins, losses, margin=1):
    """Test E[win-loss] <= margin/20. Counts must come from the fixed panel."""
    value = numerator(wins, losses, margin)
    original = wins - losses >= 80 * margin + 119
    extra = value >= 8000 * UNIT
    return dict(original=original, mixture_only=value >= 320 * UNIT,
                extra=extra, proposed=original or extra)


def compare(wins, losses, margin=1):
    if type(margin) is not int or margin not in (0, 1):
        raise ValueError("margin must be zero or one twentieth")
    up = direction(wins, losses, margin)
    down = direction(losses, wins, -margin)
    if up["proposed"] and down["proposed"]:
        raise ArithmeticError("opposite directional decisions")
    return dict(wins=wins, losses=losses, ties=N-wins-losses,
                change_pp=(wins-losses)/16, margin_pp=5*margin,
                above=up, below=down,
                outcome=("above" if up["proposed"] else
                         "below" if down["proposed"] else "inconclusive"))


def companion(rows):
    """Diagnostic only, after custody and the frozen scorer have accepted the panel."""
    if type(rows) is not list or len(rows) != 4*N:
        raise ValueError("expected 6400 assigned rows")
    grouped = {}
    for row in rows:
        if type(row) is not dict or set(row) != {"id", "arm", "success", "adverse", "state"}:
            raise ValueError("invalid row")
        i, arm, ok, bad, state = (row[k] for k in ("id", "arm", "success", "adverse", "state"))
        if type(i) is not str or not i.strip() or arm not in ("A", "B", "C", "D"):
            raise ValueError("bad ID or arm")
        block = grouped.setdefault(i, {})
        if arm in block or type(ok) is not bool or type(bad) is not bool or (ok and bad):
            raise ValueError("duplicate or invalid judgment")
        if state != "adjudicated" and (state not in ("timeout", "refusal", "malformed", "over_budget")
                                        or ok or not bad):
            raise ValueError("invalid operational failure")
        block[arm] = ok
    if len(grouped) != N or any(len(row) != 4 for row in grouped.values()):
        raise ValueError("incomplete pairing")
    result = {}
    for a, b, margin in CONTRASTS:
        wins = sum(r[a] and not r[b] for r in grouped.values())
        losses = sum(r[b] and not r[a] for r in grouped.values())
        result[a+b] = compare(wins, losses, margin)
    return dict(diagnostic_only=True, release_authorized=False, contrasts=result)


def unique(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("duplicate key")
    return obj


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=argparse.FileType("r", encoding="utf-8"))
    args = parser.parse_args()
    with args.report as f:
        report = json.load(f, object_pairs_hook=unique)
    if report.get("mode") not in ("rehearsal", "holdout"):
        parser.error("expected a custody report")
    print(json.dumps(dict(mode=report["mode"], **companion(report["rows"])), indent=2))
