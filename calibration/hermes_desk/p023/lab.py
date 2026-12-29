"""Fixed-budget falsification on the three two-instrument systems of PARALLAX-022."""
from itertools import combinations, product

from ..p022 import structures as old

# Each setting returns one bit, the parity of the specified return-path readings.
# A digit denotes a physical R preparation. Racks are set before model inference.
RACKS = {
    "anchor": ("switch", ("01", "12", "02", "0", "13", "23", "03")),
    "fork": ("cycle", ("012", "13", "0123", "12", "01", "2", "23")),
    "loop": ("relay", ("0123", "03", "123", "023", "01", "013", "012")),
    "gate": ("relay", ("1", "12", "2", "3", "23", "01", "13")),
    "cross": ("switch", ("013", "0", "02", "03", "123", "1", "12")),
    "bridge": ("cycle", ("02", "0123", "1", "03", "012", "13", "0")),
    "relative": ("switch", ("01", "23", "12", "02", "0123", "03", "13")),
    "coupled": ("cycle", ("1", "012", "13", "02", "3", "023", "0123")),
    "aperture": ("relay", ("03", "01", "13", "123", "012", "023", "2")),
}
POSITIVE = tuple(RACKS)[:6]
CONTROLS = tuple(RACKS)[6:]
ORDERS = ("native", "rewired")
PERM = dict(zip(RACKS, ("1360245", "4205163", "1234560", "3265014", "4651023",
                       "4502631", "1345602", "2350164", "4506312"), strict=True))
LABELS = "ABCDEFG"
DESIGNS = tuple("".join(c) for c in combinations(LABELS, 4))
WORDS = tuple(map("".join, product("01", repeat=4)))


def menu(rack, order):
    settings = RACKS[rack][1]
    if order == "rewired":
        settings = tuple(settings[int(i)] for i in PERM[rack])
    elif order != "native":
        raise ValueError("Bad presentation")
    return dict(zip(LABELS, settings, strict=True))


def apparatus(rig):
    """Calibrated L and independent fine return transition give the new detector readings."""
    left = {"switch": "0101", "cycle": "0110", "relay": "0011"}[rig]
    fine, reduced = old.DIAGRAMS[rig][2], old.DIAGRAMS[rig][5]
    observed = "".join(left[int(i)] for i in fine)
    return left, reduced, observed


def aggregate(bits, settings):
    return "".join(str(sum(int(bits[int(i)]) for i in row) % 2) for row in settings)


def experiment(rig, settings):
    """Compare microstate transport to the challenger making reduced predictions."""
    left, reduced, measured = apparatus(rig)
    result = {}
    for right in WORDS:
        prediction = "".join(reduced[int(i)] for i in right)
        result[right] = aggregate(prediction, settings)
    return aggregate(measured, settings), result


def misses(settings):
    """A difference pattern survives iff every selected test sees even parity."""
    zero = "0" * len(settings)
    return [d for d in WORDS[1:] if aggregate(d, settings) == zero]


def probes(rack, order, answer):
    if answer not in DESIGNS:
        raise ValueError("Expected four distinct settings in label order")
    options = menu(rack, order)
    return tuple(options[k] for k in answer)
