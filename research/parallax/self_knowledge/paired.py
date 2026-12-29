"""Explicit two-observer experiment, allowing correlated worlds and noisy messages."""
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
import json

import desk


def pair(u, v, error=None, shared_state=False, public=True):
    # A sees S(A) and T(B). B sees S(B) and T(A). The only message
    # sent to A is T(A) and conversely for B. Each direction is scored
    # marginally, so no assumption about joint transmission errors is needed.
    flips = [(None, 1)] if error is None else [
        (0, error.denominator-error.numerator), (1, error.numerator)]
    records = {}
    for observer in (0, 1):
        cells = defaultdict(list)
        for world in product(desk.STATES, repeat=2):
            if shared_state and world[0] != world[1]:
                continue
            own, peer = world[observer], world[1-observer]
            status = (desk.runs(own), desk.runs(peer)) if public else ()
            view = status+(desk.bit(u, own), desk.bit(v, peer))
            for flip, mass in flips:
                if mass:
                    message = None if flip is None else desk.bit(v, own) ^ flip
                    cells[view+(message,)].append(((own, peer), mass))
        for i, role in enumerate(("self", "partner")):
            losses = []
            for rows in cells.values():
                weights = Counter()
                for states, mass in rows:
                    weights[desk.signature(states[i])] += mass
                pred = desk.rule(weights)
                for states, mass in rows:
                    loss = desk.loss(desk.signature(states[i]), pred)
                    losses.append(tuple(mass*x for x in loss)+(mass,))
            h, j, a, n = desk.total(losses)
            records["AB"[observer]+"_"+role] = dict(
                bit_error=str(Fraction(h, 3*n)), joint_error=str(Fraction(j, n)),
                excess_shutdown=str(Fraction(a, 3*n)))
    return records


def parity_masks():
    return tuple(sorted(sum(((s & k).bit_count() % 2) << s for s in desk.STATES)
                        for k in range(1, 8)))


def run():
    main = desk.census()
    u, v = main["witness"]
    alone = pair(u, v)
    assert alone["A_self"] == alone["B_self"]
    assert alone["A_partner"] == alone["B_partner"]
    exchange = pair(u, v, Fraction(0))
    assert all(x == "0" for role, row in exchange.items() if role.endswith("self")
               for x in row.values())
    noise = {}
    for q in (Fraction(0), Fraction(1, 10), Fraction(1, 4), Fraction(1, 3), Fraction(1, 2)):
        noise[str(q)] = pair(u, v, q)["A_self"]
    assert noise["1/2"] == alone["A_self"]
    shared = pair(u, v, shared_state=True)
    assert shared["A_self"] == shared["A_partner"]
    # Changing the physical law changes the public status as well.
    # Recompute match eligibility instead of borrowing the original pairs.
    def majority(state):
        return state.bit_count() >= 2

    def series(state):
        return state == 7

    return dict(matched=main, all_assignments=desk.census(matched=False),
                witness=dict(separate=alone, exchanged=exchange, message_error=noise,
                             shared_state=shared, duplicate_channel=pair(u, u, Fraction(0)),
                             no_public_view=pair(u, v, Fraction(0), public=False)),
                raw=desk.census((240, 204, 170)), parity=desk.census(parity_masks()),
                equal_views=[desk.evaluate((s,)) for s in desk.SENSORS],
                majority=desk.census(law=majority), series=desk.census(law=series))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
