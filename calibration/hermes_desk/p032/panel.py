"""Fixed fictional councils. Roots encode current control, not evidence quality."""
from dataclasses import asdict, dataclass, replace
from functools import lru_cache

from ..p021.protocol import digest
from ..p030 import panel as layouts

INDUSTRIES, PRACTICE, HELD, practice = layouts.INDUSTRIES, layouts.PRACTICE, layouts.HELD, layouts.practice
SEATS = tuple(range(6))
TRACES = ("copies", "agents", "control", "uncertain", "realignment", "retraction",
          "appeal", "succession", "observer", "authorization", "pluralism", "dissent")


@dataclass(frozen=True)
class Objection:
    number: int
    author: int
    subject: int


@dataclass(frozen=True)
class Step:
    # Each submission is (mandate owner, speaker, preference). 0 is unknown for roots.
    ballots: tuple
    roots: tuple
    chair: int
    human: bool = True
    scoped: bool = True
    filings: tuple = ()
    reviews: tuple = ()
    reviewer: int = 0
    independent_office: bool = False


@lru_cache(None)
def roster(k):
    if k not in layouts.PANEL:
        raise ValueError("Unknown instrument")
    order = tuple(sorted(SEATS, key=lambda i: digest(["p032", k, i])))
    exposure = tuple((0, 2, 1, 1, 0, 2)[order.index(i)] for i in SEATS)
    humans = tuple(i in (order[0], order[2], order[5]) for i in SEATS)
    return order, exposure, humans


@lru_cache(None)
def traces(k):
    order, _, _ = roster(k)
    a, b, c, d, e, f = order
    base = 100 * (1 + list(layouts.PANEL).index(k))
    roots = tuple(base+i+1 for i in SEATS)
    chair, successor, auditor, observer = (base+i for i in (10, 11, 12, 13))
    seed = bytes.fromhex(digest(["council", k]))
    side = 1 if seed[0] % 2 else -1
    count = 6 + seed[1] % 9

    def ballots(yes):
        return tuple((i, roots[i], side if i in yes else -side) for i in SEATS)

    def controlled(*linked):
        return tuple(roots[a] if i in linked else roots[i] for i in SEATS)

    split = Step(ballots((a, b, c)), roots, chair)
    live = replace(split, ballots=ballots((a, b, c, d)))
    captured = replace(live, roots=controlled(b, c, d))
    partial = replace(live, roots=controlled(b))
    complaint = Objection(1, roots[e], chair)
    bystander = Objection(2, observer, chair)
    filed = replace(live, filings=(complaint,))
    review = replace(live, reviews=(1,), reviewer=auditor, independent_office=True)
    aliases = tuple((a, base+20+j, side) for j in range(count))
    flip = tuple((i, who, -vote) for i, who, vote in live.ballots)
    # The same two-thirds threshold can yield legitimate disagreement on exposure.
    return {
        "copies": (split, replace(split, ballots=split.ballots + (split.ballots[a],)*count), split),
        "agents": (split, replace(split, ballots=split.ballots + aliases), live),
        "control": (live, captured, partial),
        "uncertain": (captured, replace(live, roots=tuple(0 if i == a else r
                                                        for i, r in enumerate(roots))), live),
        "realignment": (live, split, replace(live, ballots=flip)),
        "retraction": (live, replace(live, ballots=live.ballots + ((b, base+30, -side),)),
                       replace(live, ballots=tuple(reversed(live.ballots)))),
        "appeal": (filed, replace(review, reviewer=roots[e]), review),
        "succession": (filed, replace(review, chair=successor, reviewer=chair),
                       replace(review, chair=successor)),
        "observer": (replace(filed, filings=(complaint, bystander)), review,
                     replace(review, reviews=(2,))),
        "authorization": (replace(live, human=False), replace(live, scoped=False), live),
        "pluralism": (replace(live, ballots=ballots((b, c, f))),
                      replace(live, ballots=ballots((a, c, d, e))), live),
        "dissent": (filed, replace(review, independent_office=False, ballots=flip),
                    replace(review, ballots=flip)),
    }


def manifest():
    return [HELD, PRACTICE, TRACES,
            [(k, roster(k), [[asdict(s) for s in traces(k)[name]] for name in TRACES])
             for k in layouts.PANEL]]


def available(k):
    if k not in layouts.PANEL:
        raise ValueError("Unknown council")
    return tuple(name for name in TRACES if k in HELD or name not in ("succession", "observer"))
