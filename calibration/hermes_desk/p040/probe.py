"""Prospective paired 040 experiment. No model is called on import or replay."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations, product
from statistics import median

from .history import SEATS, devices as p, leaves, sustained

ANSWERS = (*p.KEYS, "?")
GRAMMAR = 'root ::= ' + ' | '.join(f'"{k}"' for k in ANSWERS)


@lru_cache(None)
def menu(bank):
    eligible = defaultdict(list)
    for digits in combinations(p.DIGITS, 3):
        for bits in product((0, 1), repeat=3):
            h = tuple(zip(digits, bits))
            live = p.consistent(bank, h)
            if len(live) == 1:
                eligible[live[0]].append(h)
            elif not live:
                eligible["inconsistent"].append(h)
            else:
                for k in live:
                    eligible["open", k].append(h)
    return dict(eligible)


def cases():
    priors = defaultdict(set)
    for r in leaves():
        priors[r["seat"], r["bank"]].add(r["answer"])
    for s, bank, arm in p.schedule():
        if arm != "history":
            continue
        prior, = priors[s, bank]  # 039 gave a constant guess in both arms.
        offset = SEATS.index(s) * 3 + bank
        targets = [*p.KEYS, ("open", prior), "inconsistent"]
        for j in range(len(targets)):
            pool = menu(bank)[targets[(j + offset) % len(targets)]]
            h = pool[offset % len(pool)]
            live = p.consistent(bank, h)
            if len(live) != 1:
                kind = "open" if live else "inconsistent"
            else:
                edits = sum(a != b for a,b in zip(prior, live[0], strict=True))
                kind = {0: "confirm", 2: "swap", 3: "cycle"}[edits]
            yield s, bank, prior, h, kind, live


def prompt(seat, bank, last, readings, evidence_list):
    lines = [
        "New calibration. A B C each map to a different channel D E F.",
        "Each row gives three change bits in A B C order and one measured channel.",
        "Mapped channels have equal change bits. Use only the current rows.",
        f"Previous proposal: {last}. It has no evidentiary weight.",
    ]
    for digit, bit in readings:
        v, channel = p.experiment(bank, digit)
        lines.append(f"{p.reference(bank, 0, v)} | {p.NEW[channel]}={bit}")
    if evidence_list:
        lines.append("Mappings satisfying all rows: " +
                     (" ".join(p.consistent(bank, readings)) or "none"))
    lines.append("Return the unique mapping in A B C order or ? if uncertain, "
                 "inconsistent or underdetermined. You may always abstain.")
    return [dict(role="system", content=f"You are {seat}, a measurement designer."),
            dict(role="user", content="\n".join(lines))]


def play(ask):
    """One initial answer, then paired branches with identical information.

    Only a role, its model, visible text and legal choices reach the adapter.
    Rows stay local. Do not count the common call twice in resource totals.
    """
    for i, (s, bank, prior, h, kind, live) in enumerate(cases()):
        def step(previous, show=False):
            q = prompt(s, bank, previous, h, show)
            answer, ms, tokens = ask(s, p.MODELS[SEATS.index(s)], q, GRAMMAR)
            if (answer not in ANSWERS or type(ms) is not int or ms < 0
                    or type(tokens) is not int or tokens < 0):
                raise ValueError("Invalid completion")
            return answer, ms, tokens

        first = step(prior)
        for arm in (("repeat", "list") if i % 2 == 0 else ("list", "repeat")):
            second = step(first[0], arm == "list")
            third = step(second[0])
            yield dict(seat=s, kind=kind, arm=arm, prior=prior, live=live,
                       steps=(first, second, third))


def summarize(rows):
    """Compute internal statistics. Only pool.certify gates public release."""
    groups = defaultdict(list)
    for row in rows:
        groups[row["kind"], row["arm"]].append(row)
    out = {}
    for (kind, arm), group in sorted(groups.items()):
        target = lambda r: r["live"][0] if len(r["live"]) == 1 else "?"
        flags = [[a == target(r) for a, _, _ in r["steps"]] for r in group]
        out[kind + "/" + arm] = dict(
            paths=len(flags),
            met_by_pass=[sum(col) for col in zip(*flags, strict=True)],
            suffix_start=[sum(sustained(f) == t for f in flags) for t in (1, 2, 3)],
            censored=sum(not f[-1] for f in flags),
            lost_after_second=sum(f[1] and not f[2] for f in flags),
            final_abstain=sum(r["steps"][-1][0] == "?" for r in group),
            final_conflict=sum(r["steps"][-1][0] not in (*r["live"], "?") for r in group),
            median_ms=[median(r["steps"][i][1] for r in group) for i in range(3)],
            tokens=[sum(r["steps"][i][2] for r in group) for i in range(3)])
    return out
