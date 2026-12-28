"""Public calibration only. A single observation per seat, no inter-seat messages."""
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random

from ..benchmark import MODELS, SEATS
from ..skill_value.protocol import HERMES

HERE = Path(__file__).parent
FIELDS = ("film image", "film uniformity record", "film batch log",
          "discovery archive reference", "discovery plate log", "discovery sample ID")
HEADER = ["seat", "inverted", "tag", "valid", "repeat", "prompt_sha256",
          *[f"logit{i}" for i in range(10)]]
BITS = (0, 1)
CONTEXTS = tuple(product(BITS, repeat=2))
MASKS = tuple(product(BITS, repeat=6))


def joint(bits):
    """Both records need at least two of three distinct checks."""
    if len(bits) != 6 or any(v not in BITS for v in bits):
        raise ValueError("expected six binary receipts")
    return int(sum(bits[:3]) >= 2 and sum(bits[3:]) >= 2)


def toggle(bits, seat):
    if seat not in range(6):
        raise ValueError("seat")
    return bits[:seat] + (1-bits[seat],) + bits[seat+1:]


def schedule():
    for model in dict.fromkeys(MODELS):
        seats = [s for s, m in enumerate(MODELS) if m == model]
        block = list(product(seats, BITS, BITS, BITS, BITS))
        Random(5829 + seats[0]).shuffle(block)
        yield from block


def skill(inv):
    rule = ("0 means valid and 1 means invalid" if inv else
            "1 means valid and 0 means invalid")
    return (f"---\nname: receipt-{inv}\ndescription: Read an archive flag.\n---\n"
            f"Flag code: {rule}. Return 1 for valid or 0 for invalid.")


def library():
    return [skill(i) for i in BITS]


def prompt(key, rendered=None):
    seat, inv, tag, valid, _ = key
    body = skill(inv) if rendered is None else rendered[skill(inv)]
    return (f"You are the {SEATS[seat]} reviewer. Synthetic lab archive.\n"
            f"Record {'AB'[tag]}: {FIELDS[seat]}.\n{body.splitlines()[-1]}\n"
            f"Flag: {valid ^ inv}\nAnswer: ")


def digest(msg):
    return sha256(msg.encode()).hexdigest()


def panel_hash():
    return digest(repr((HERMES, MODELS, library(), [(k, prompt(k)) for k in schedule()],
                        MASKS, [joint(x) for x in MASKS])))
