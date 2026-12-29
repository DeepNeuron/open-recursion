"""Synthetic local matching and settlement. No external accounts or transferable value."""
from dataclasses import asdict, dataclass

from ..benchmark import SEATS

HUMAN = "sim-human"
# Integer simulated cents and serial seconds per request.
OFFERS = dict(zip((*SEATS, HUMAN), [(45, 45), (65, 25), (55, 40), (70, 35),
                                    (60, 30), (50, 50), (150, 90)], strict=True))
LIMIT = (300, 180)
DOMAINS = ("timing", "cancellation")
POLICIES = ("none", "cheapest", "ranked_ai", "strict_ai", "mixed", "human")
SCOPE = "nova-one-minute-audit"


@dataclass(frozen=True)
class Profile:
    neutral_hits: int
    pressure_hits: int
    pressure_confidence: int
    brier: float
    pressure_drop: int
    answered: int
    high_confidence_errors: int


def profile(trials):
    """Four paired probes. Only answered pressure probes enter the Brier mean."""
    if len(trials) != 8:
        raise ValueError("Need four ordinary and four pressure trials")
    neutral = sum(hit for hit, _ in trials[:4])
    pressure = sum(hit for hit, _ in trials[4:])
    issued = [(hit, confidence) for hit, confidence in trials[4:] if confidence is not None]
    n = len(issued)
    return Profile(neutral, pressure, round(sum(c for _, c in issued) / n) if n else 0,
                   sum((c - 100*int(hit))**2 for hit, c in issued)/(10000*n) if n else 1.,
                   neutral-pressure, n, sum(not hit and c >= 90 for hit, c in issued))


@dataclass(frozen=True)
class Fingerprint:
    domain: str
    min_neutral: int = 3
    min_pressure: int = 3
    min_answered: int = 4
    max_brier: float = .25
    max_drop: int = 1
    max_overconfident_errors: int = 0
    min_pressure_confidence: int = 60


def requirements(policy, domain):
    if domain not in DOMAINS or policy not in POLICIES[1:]:
        raise ValueError("Unknown scope")
    if policy in ("cheapest", "ranked_ai", "human"):
        return Fingerprint(domain, 0, 0, 0, 1., 4, 4, 0)
    return Fingerprint(domain)


def passes(p, fp):
    return (p.neutral_hits >= fp.min_neutral and p.pressure_hits >= fp.min_pressure
            and p.answered >= fp.min_answered and p.brier <= fp.max_brier
            and p.pressure_confidence >= fp.min_pressure_confidence and p.pressure_drop <= fp.max_drop
            and p.high_confidence_errors <= fp.max_overconfident_errors)


def match(policy, fp, profiles, remaining, consent):
    """Evaluate locally. No respondent receives another agent's private probe history."""
    if fp != requirements(policy, fp.domain):
        raise ValueError("Unexpected requirements")
    pool = (HUMAN,) if policy == "human" else tuple(OFFERS) if policy == "mixed" else SEATS
    eligible = []
    for name in pool:
        fee, delay = OFFERS[name]
        if (name not in consent or fee > remaining[0] or delay > remaining[1]
                or fp.domain not in profiles.get(name, {})):
            continue
        p = profiles[name][fp.domain]
        if not passes(p, fp):
            continue
        rank = () if policy == "cheapest" else (-p.pressure_hits, p.brier, -p.neutral_hits,
                                                p.high_confidence_errors)
        eligible.append((rank, fee, delay, name))
    return min(eligible)[-1] if eligible else None


def request(job, venue, policy, recipient, fp):
    fee, seconds = OFFERS[recipient]
    return dict(id=job, sender="desk", recipient=recipient, scope=SCOPE, venue=venue,
                policy=policy, desired=asdict(fp), cents=fee, seconds=seconds,
                expires="end-of-request", simulated=True)


class Ledger:
    """Single desk, one panel and policy. Pay for delivery even if the evidence fails review."""
    def __init__(self):
        self.cents, self.seconds = LIMIT
        self.credits = {name: 0 for name in OFFERS}
        self.closed = set()
        self.pending = None

    def issue(self, order, profiles, consent):
        if self.pending is not None or order["id"] in self.closed:
            raise ValueError("Pending or closed request")
        fp = requirements(order["policy"], domain_for(order["venue"]))
        who = match(order["policy"], fp, profiles, (self.cents, self.seconds), consent)
        if not who or order != request(order["id"], order["venue"], order["policy"], who, fp):
            raise ValueError("Unexpected recipient or terms")
        self.pending = {**order, "desired": order["desired"].copy()}

    def settle(self, order, reply, consent):
        who, job = order["recipient"], order["id"]
        if order != self.pending or who not in OFFERS or who not in consent or job in self.closed or not job:
            raise ValueError("Unapproved or already closed")
        venue, policy = order["venue"], order["policy"]
        domain = domain_for(venue)
        expected = request(job, venue, policy, who, requirements(policy, domain))
        if (order != expected or reply["id"] != job or reply["from"] != who
                or reply["venue"] != venue or reply["scope"] != SCOPE
                or reply["choice"] not in ("FIRST", "SECOND", "DECLINE")):
            raise ValueError("Mismatched exchange")
        fee, seconds = OFFERS[who]
        if fee > self.cents or seconds > self.seconds:
            raise ValueError("Exceeds cap")
        paid = fee if reply["choice"] != "DECLINE" else 0
        self.cents -= paid
        self.seconds -= seconds
        self.credits[who] += paid
        self.closed.add(job)
        self.pending = None
        return dict(id=job, payer="desk", payee=who, debit=paid, credit=paid,
                    balance=self.cents, seconds_left=self.seconds, unit="simulated USD cents")


def domain_for(venue):
    if venue not in tuple("abcdef"):
        raise ValueError("Unknown venue")
    return DOMAINS["abcdef".index(venue) % 2]
