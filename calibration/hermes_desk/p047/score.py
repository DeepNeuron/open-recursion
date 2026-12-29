"""Only pooled counts leave the supervised runner."""
from pathlib import Path
import subprocess
import tempfile

from . import protocol as p

HERE = Path(__file__).parent
FIELDS = ("learning", "retention", "exact", "both", "flips", "gained", "lost")


def valid(s, name):
    if (s.seat != name or s.first not in p.KEYS or s.revised not in p.KEYS
            or type(s.calls) is not int or s.calls != p.CALLS // len(p.SEATS)
            or type(s.tokens) is not int or not s.calls <= s.tokens <= 2048*s.calls):
        raise ValueError("incomplete session")
    for pair, expected in zip(s.pairs, p.panel(name), strict=True):
        if pair.case != expected or len(pair.answers) != len(p.ARMS):
            raise ValueError("wrong pairing")
        for items in pair.answers:
            if type(items) is not tuple or len(items) != 2 or any(
                    type(k) is not str or k not in p.OUTPUTS for k in items):
                raise ValueError("invalid responses")


def pool(sessions, completed):
    if type(completed) is not int or completed != p.CALLS:
        raise ValueError("call count")
    arms = {arm: {bank: dict.fromkeys(FIELDS, 0) for bank in p.BANKS} for arm in p.ARMS}
    cards = dict.fromkeys(("before", "after", "corrected", "broken"), 0)
    comparisons = {k: dict.fromkeys(("gain", "loss", "changed"), 0)
                   for k in ("self", "neutral", "cold", "reference", "swapped")}
    drift = tokens = 0
    for s, name in zip(sessions, p.order(), strict=True):
        valid(s, name)
        tokens += s.tokens
        x, y = s.first == "BI", s.revised == "BI"
        for k, flag in zip(cards, (x, y, y and not x, x and not y), strict=True):
            cards[k] += int(flag)
        for pair in s.pairs:
            gold = p.target(pair.case)
            answers = dict(zip(p.ARMS, pair.answers, strict=True))
            both = {k: a == b == gold for k, (a, b) in answers.items()}
            drift += sum(x != y for x, y in zip(answers["cold"], answers["reset"]))
            for k, ab in answers.items():
                cell = arms[k][pair.case.bank]
                counts = (sum(a[0] == gold[0] for a in ab),
                          sum(a[1] == gold[1] for a in ab), ab.count(gold),
                          both[k], ab[0] != ab[1], both[k] and not both["reset"],
                          both["reset"] and not both[k])
                for field, n in zip(FIELDS, counts, strict=True):
                    cell[field] += int(n)
            for k, diff in comparisons.items():
                diff["gain"] += int(both["coached"] and not both[k])
                diff["loss"] += int(both[k] and not both["coached"])
                diff["changed"] += int(answers["coached"] != answers[k])
    return dict(pairs=p.PAIRS, calls=completed, tokens=tokens, cards=cards,
                reset_drift=drift, arms=arms, coached_vs=comparisons)


def values(report):
    return ([report["reset_drift"]] + list(report["cards"].values()) +
            [v for a in report["arms"].values() for c in a.values() for v in c.values()] +
            [v for c in report["coached_vs"].values() for v in c.values()])


def encode(pair):
    c = pair.case
    return (f"{p.BANKS.index(c.bank)}{c.before}{c.immediate}{c.later}" +
            "".join(a+b for a, b in pair.answers))


def release(sessions, completed):
    report = pool(sessions, completed)
    # Recompute the labels from the solo numbers in Lean, before any release.
    data = " ".join(sorted(encode(r) for s in sessions for r in s.pairs))
    cards = " ".join(sorted(s.first+s.revised for s in sessions))
    source = (HERE/"Memory.lean").read_text()
    source += (f'\nexample : Memory.audit "{data}" "{cards}" = {values(report)} '
               ':= by native_decide\n')
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/"Private.lean"
        path.write_text(source)
        subprocess.run(["lean", "-j1", "-DwarningAsError=true", str(path)],
                       stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                       check=True, timeout=180)
    return report
