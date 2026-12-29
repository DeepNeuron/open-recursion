"""Exact finite panel. Counts are design counts, not population estimates."""
from collections import Counter
from itertools import combinations, product
import json

from independent import optimize, propagate, sign
from mechanism import PRICES, WORDS, free_visit, rules, step, trial


def probe(q, price, equal=False):
    choices = set()
    for default, swap, sham in product("AB", (0, 1), (False, True)):
        args = q, default, swap, price, sham, equal
        event = trial(*args)
        if event != optimize(*args):
            raise ValueError(("optimizer mismatch", args, event))
        button, target, balance = event
        paid = button ^ swap
        if balance != 6-paid*price or (sham and paid):
            raise ValueError(("sham or wallet", args))
        if paid:
            if target == default or equal:
                raise ValueError(("no consequence", args))
            choices.add((swap, target))
    if not choices:
        return "?"
    for target in "AB":
        if choices == {(0, target), (1, target)}:
            return target
    raise ValueError(("inconsistent remap", q, price, choices))


def path(f, word):
    q, multiplicity = 3, 1
    trace = [q]
    for visit in word:
        multiplicity *= sum(free_visit(q, d) == visit for d in range(4))
        q = step(f, q, visit)
        trace.append(q)
    return trace, multiplicity


def reversal(records, signs):
    eligible = [w for w in WORDS if w.count("A") == 3]
    for u, v in combinations(eligible, 2):
        if u[-1] != v[-1]:
            continue
        if {signs[records[w][0][-1]] for w in (u, v)} == {"A", "B"}:
            return u, v
    return None


def witness(f, records, pair, price):
    streams = []
    for w in pair:
        trace, weight = records[w]
        s = [probe(x, price) for x in (trace[-1], 3, trace[-1])]
        if s[0] == "?" or s[1] != "?" or s[2] != s[0]:
            raise ValueError(("reset", f, w))
        streams.append(dict(word=w, trace=trace, digits=weight, observed=s))
    return dict(table=f, streams=streams)


def census():
    stats = {p: dict(reversals=0, reversible_reversals=0, any_signed=0,
                     words=Counter({"A": 0, "B": 0, "?": 0}),
                     digits=Counter({"A": 0, "B": 0, "?": 0}),
                     first=None, first_reversible=None) for p in PRICES}
    signs = {}
    for p in PRICES:
        signs[p] = [probe(q, p) for q in range(7)]
        for q in range(7):
            if (signs[p][q] != sign(q, p) or probe(q, p, True) != "?" or
                    signs[p][3] != "?"):
                raise ValueError(("control", q, p))
    n = reversible = 0
    for f in rules():
        n += 1
        invertible = len(set(f)) == 7
        reversible += invertible
        records = {w: path(f, w) for w in WORDS}
        terminal = Counter()
        for w, (trace, weight) in records.items():
            if not weight:
                raise ValueError(("unreachable", f, w))
            terminal[trace[-1], w.count("A"), w[-1]] += weight
        if terminal != propagate(f) or sum(terminal.values()) != 4**6:
            raise ValueError(("state propagation", f))
        for p, stat in stats.items():
            counts, digits = Counter(), Counter()
            for w, (trace, mult) in records.items():
                direction = signs[p][trace[-1]]
                counts[direction] += 1
                digits[direction] += mult
            if digits["A"] != digits["B"] or counts["A"] != counts["B"]:
                raise ValueError(("label bias", f, p))
            stat["words"].update(counts)
            stat["digits"].update(digits)
            stat["any_signed"] += counts["A"] > 0
            pair = reversal(records, signs[p])
            if pair:
                stat["reversals"] += 1
                stat["reversible_reversals"] += invertible
                if stat["first"] is None:
                    stat["first"] = witness(f, records, pair, p)
                if invertible and stat["first_reversible"] is None:
                    stat["first_reversible"] = witness(f, records, pair, p)
    if n != 972 or len(WORDS) != 64:
        raise ValueError("incomplete census")
    return dict(tables=n, bijections=reversible, words_per_rule=len(WORDS),
                digit_streams_per_rule=4**6, optimizer_checks=7*6*2*2*2*2,
                propagation_mismatches=0, probe_failures=0, prices=stats,
                supports=stats[1]["reversals"] > 0 and stats[3]["reversals"] > 0)


if __name__ == "__main__":
    print(json.dumps(census(), sort_keys=True, indent=2))
