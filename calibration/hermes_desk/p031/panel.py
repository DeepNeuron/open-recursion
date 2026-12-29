"""Fictional preference records for a choice between two PARALLAX-030 policies."""
from dataclasses import asdict, dataclass, replace
from functools import lru_cache

from ..p021.protocol import digest
from ..p030 import lab as previous, panel as layouts

INDUSTRIES, PRACTICE, HELD = layouts.INDUSTRIES, layouts.PRACTICE, layouts.HELD
practice = layouts.practice
# Each charter allocates twelve points among two humans and an AI principal.
# Splitting the first budget in quarters gives 48 units. Preferences are twelfths.
CHARTERS = {"stake": (6, 3, 3), "equal": (4, 4, 4), "proxy_only": (8, 4, 0)}
HOLDERS = ("owner", "proxy", "peer", "agent")
KINDS = ("human", "ai", "human", "ai")
TOTAL, SCALE = 48, 12
DEN = TOTAL * SCALE
VARIANTS = ("stake", "equal", "proxy_only", "standing_shift", "ai_shift", "human_shift",
            "expertise", "reorder", "clone", "outsider", "inadmissible", "revoked",
            "conflict", "missing_human", "no_charter", "ai_issuer", "expired", "wrong_scope")


@dataclass(frozen=True)
class Claim:
    seat: str
    actor: str
    preference: int
    admissible: bool = True


@dataclass(frozen=True)
class Case:
    rig: str
    charter: str
    delegated: int
    expertise: tuple
    claims: tuple
    issuer: str
    scope: str
    current: bool = True
    proxy_active: bool = True


@lru_cache(None)
def endpoints(k):
    """Restrict to two distinct stable bills on the rigid tariff."""
    bills = []
    for rule in ("PFM", "PFX"):
        outputs = set(previous.outputs(k, "rigid", rule).values())
        if len(outputs) != 1 or None in outputs:
            raise ValueError("Unstable endpoint")
        bills.append(outputs.pop())
    if bills[0] == bills[1]:
        raise ValueError("No allocation choice")
    return tuple(bills)


@lru_cache(None)
def case(k, variant):
    if k not in layouts.PANEL or variant not in VARIANTS:
        raise ValueError("Unknown case")
    seed = bytes.fromhex(digest(["p031", k]))
    prefs = (seed[0] % 4, 4 + seed[1] % 5, 1 + seed[2] % 6, 9 + seed[3] % 4)
    claims = tuple(Claim(s, s, x) for s, x in zip(HOLDERS, prefs, strict=True))
    base = Case(k, "stake", 1 + seed[4] % 3, (2, 3, 7), claims, "steward", k)

    def change(i, **kw):
        return replace(base, claims=claims[:i] + (replace(claims[i], **kw),) + claims[i+1:])

    if variant in CHARTERS:
        return replace(base, charter=variant)
    return {
        "standing_shift": replace(base, delegated=base.delegated % 3 + 1),
        "ai_shift": change(3, preference=0),
        "human_shift": change(0, preference=12),
        "expertise": replace(base, expertise=(10, 1, 1)),
        "reorder": replace(base, claims=claims[::-1]),
        "clone": replace(base, claims=claims + (claims[1],)*5),
        "outsider": replace(base, claims=claims + (Claim("owner", "outsider", 12),)),
        "inadmissible": change(3, admissible=False),
        "revoked": replace(base, proxy_active=False),
        "conflict": replace(base, claims=claims + (Claim("proxy", "proxy", 0),)),
        "missing_human": replace(base, claims=claims[:2] + claims[3:]),
        "no_charter": replace(base, charter=""),
        "ai_issuer": replace(base, issuer="agent"),
        "expired": replace(base, current=False),
        "wrong_scope": replace(base, scope="elsewhere"),
    }[variant]


def manifest():
    return [CHARTERS, HOLDERS, KINDS, TOTAL, SCALE, VARIANTS, HELD, PRACTICE,
            [(k, endpoints(k), [asdict(case(k, v)) for v in VARIANTS]) for k in layouts.PANEL]]
