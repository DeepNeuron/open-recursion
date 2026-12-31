"""Offline client evidence for A2A #2670. No task is sent or modified."""
from dataclasses import asdict, dataclass

from playground.parallax.live.retry_lineage import Head, Split, restore
from playground.parallax.live.retry_restart import Checkpoint
from playground.parallax.live.retry_scope import COMPLETED, FAILED

TASK = "task-7"
SOURCE = "task-7/commit-reader"


@dataclass(frozen=True)
class Branch:
    lineage: str
    epoch: int
    head: Head
    saved: Split


@dataclass(frozen=True)
class Read:
    """The simulation assumes trusted delivery. A source string proves nothing."""
    task: str
    source: str
    read_id: str
    lineage: str
    epoch: int
    head: Head


@dataclass(frozen=True)
class Finding:
    lineage: str
    epoch: int
    candidate: Head
    scope: str
    reason: str


@dataclass(frozen=True)
class Receipt:
    task: str
    required_source: str
    read_id: str
    evidence_state: str
    observations: tuple
    findings: tuple


def fork(a=3, b=8):
    checkpoint = Checkpoint(COMPLETED, FAILED)
    pair = Split.capture(TASK, 7, checkpoint)
    head = Head.commit(TASK, 7, checkpoint)
    return Branch("A", a, head, pair), Branch("B", b, head, pair)


def selection(branch, read_id):
    return Read(TASK, SOURCE, read_id, branch.lineage, branch.epoch, branch.head)


def assess(branches, read_id, reads=(), *, closed=False):
    """Grade one shared snapshot. Closed means no selector in the declared model."""
    branches, reads = tuple(branches), tuple(reads)
    if not isinstance(read_id, str) or not read_id.strip():
        raise ValueError("A grade needs its own read ID")
    if len(branches) != 2:
        raise ValueError("Expected two replicas")
    valid = all(isinstance(b.lineage, str) and b.lineage.strip()
                and type(b.epoch) is int and b.epoch >= 0 for b in branches)
    chosen = None
    if not valid or branches[0].lineage == branches[1].lineage:
        state = "invalid fork"
    elif closed and reads:
        state = "inconsistent evidence model"
    elif closed:
        state = "unrecoverable within declared interface"
    elif not reads:
        state = "availability unknown"
    elif any(r != reads[0] for r in reads):
        state = "conflicting reads"
    else:
        r = reads[0]
        matches = [b for b in branches if type(r.epoch) is int
                   and r == selection(b, read_id) and r.head.task == TASK]
        if not matches:
            state = "no matching selection"
        elif restore(TASK, matches[0].saved, matches[0].head) is None:
            state = "invalid selected checkpoint"
        else:
            chosen, state = matches[0], "selected at this read"

    findings = tuple(Finding(b.lineage, b.epoch, b.head,
                             "latest application" if b == chosen else "unknown",
                             "not selected" if chosen and b != chosen else state)
                     for b in branches)
    return Receipt(TASK, SOURCE, read_id, state, reads, findings)


def public(receipt):
    row = asdict(receipt)
    for item in row["findings"]:
        head = item["candidate"]
        head["digest"] = head["digest"].hex()
    for r in row["observations"]:
        r["head"]["digest"] = r["head"]["digest"].hex()
    return row


def replay():
    sides = fork()
    # Local counterfactuals only. Equal status and usage cannot select a branch.
    results = {}
    for b in sides:
        checkpoint = restore(TASK, b.saved, b.head)
        results[b.lineage] = asdict(checkpoint.advance("retry", COMPLETED).total())
    first = assess(sides, "r0")
    return {
        "local_simulations": results,
        "no_read": public(first),
        "separate_closed_interface": public(assess(sides, "r0", closed=True)),
        "later_alternatives": [public(assess(sides, "r1", [selection(b, "r1")]))
                               for b in sides],
    }
