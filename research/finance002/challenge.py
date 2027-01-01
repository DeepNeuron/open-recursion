"""Find shortest disagreements with five plausible but weaker consent rules."""
from itertools import product

from .model import Event as E, trace


def shortcuts(events: tuple[E, ...]) -> dict[str, bool]:
    """All five readers are asked the same final question about A."""
    current = None
    approved = set()
    confirmed = estimate = False
    for event in events:
        if event is E.READ:
            estimate = True
        elif event in (E.PREVIEW_A, E.PREVIEW_B):
            current = event
            confirmed = False
        elif event is E.YES_A and current is E.PREVIEW_A:
            approved.add(current)
            confirmed = True
        elif event in (E.REVOKE, E.LAPSE):
            current = None
            confirmed = False
        elif event is E.CHECK_A and current is E.PREVIEW_A and confirmed:
            current = None
            confirmed = False
    return {
        "estimate as permission": estimate,
        "preview as permission": current is E.PREVIEW_A,
        "remember any prior confirmation": bool(approved),
        "reuse when terms match": current is E.PREVIEW_A and current in approved,
        "deny everything": False,
    }


def witnesses():
    # Breadth first over a declared subset. Each probe ends in a check of A.
    alphabet = (E.READ, E.PREVIEW_A, E.YES_A, E.REVOKE, E.PREVIEW_B, E.CHECK_A)
    found = {}
    for length in range(5):
        for events in product(alphabet, repeat=length):
            probe = events + (E.CHECK_A,)
            expected = length in trace(probe)
            for name, predicted in shortcuts(events).items():
                if predicted != expected and name not in found:
                    found[name] = (tuple(e.name for e in probe), expected)
    return found


if __name__ == "__main__":
    for name, (probe, allowed) in witnesses().items():
        print(name, " / ".join(probe), "reference permits" if allowed else "reference denies")
