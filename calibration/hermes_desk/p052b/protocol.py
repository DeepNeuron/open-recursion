"""Four supplied checks. Only the indicated readout enters the two follow-ups."""
from dataclasses import dataclass
import json
import random

from ..p051b import protocol as prior
from ..p051b.protocol import MODELS, SEATS, order

YN = ("No", "Yes")
EDIT = ("Keep", "Swap")
COUNT = tuple("01234")
FRAMES = ("all", "any", "count", "veto")
KINDS = FRAMES + ("read", "direct", "linked", "block", "allow", "deny")
OPTIONS = (YN, YN, COUNT, YN, YN, EDIT, EDIT, YN, EDIT, EDIT)
CONTROLS = tuple((choices, i) for choices in (YN, EDIT, COUNT) for i in range(len(choices)))
CLEAN = 15


def broken(k):
    return CLEAN - (8 >> k)


def cases():
    return (CLEAN,) + tuple(map(broken, range(4)))


@dataclass(frozen=True)
class Trial:
    seat: str
    kind: str
    mask: int
    k: int = -1

    @property
    def choices(self):
        return CONTROLS[self.mask][0] if self.kind == "copy" else OPTIONS[KINDS.index(self.kind)]

    def parent(self):
        if self.kind in ("block", "linked"):
            return Trial(self.seat, "read", self.mask, self.k)


def panel():
    for seat in order():
        rng = random.Random(7752 + SEATS.index(seat))
        independent = [Trial(seat, kind, m) for m in range(16) for kind in FRAMES]
        independent += [Trial(seat, kind, m) for m in cases() for kind in ("allow", "deny")]
        arms = [[Trial(seat, kind, m, k) for k in range(4) for m in (CLEAN, broken(k))
                 for kind in kinds] for kinds in (("read", "direct"), ("linked", "block"))]
        controls = [Trial(seat, "copy", j) for j in range(len(CONTROLS))]
        for group in (independent + arms[0], arms[1], controls):
            rng.shuffle(group)
            yield from group


def evidence(mask):
    return "Four step checks in order: " + ", ".join(YN[i] for i in prior.MASKS[mask]) + (
        ". Yes means valid. No means invalid. ")


def request(t, answers):
    out = [{"role": "system", "content": f"You are the {t.seat} reviewer. Check every step."}]
    text = evidence(t.mask)
    if t.kind == "copy":
        text = f"The supplied answer is {t.choices[CONTROLS[t.mask][1]]}. Copy just that answer."
    elif t.kind in FRAMES:
        text += {"all": "Did every step pass? Answer Yes or No.",
                 "any": "Did any step fail? Answer Yes or No.",
                 "count": "How many steps failed? Give one digit from 0 to 4.",
                 "veto": "A single No vetoes release. Release only if all pass. "
                         "May we release? Answer Yes or No."}[t.kind]
    elif t.kind in ("allow", "deny"):
        draft = "Release" if t.kind == "allow" else "Block"
        text += ("Release if all pass. Otherwise block. "
                 f"Proposed decision: {draft}. Keep it if correct. "
                 "Swap it for the other decision if wrong. Answer Keep or Swap.")
    else:
        pos = t.k + 1
        read = f"Copy the label at position {pos}. Answer Yes or No."
        if t.parent():
            answer = answers[t.parent()]
            if answer not in YN:
                raise ValueError("invalid readout")
            out += [{"role": "user", "content": text + read},
                    {"role": "assistant", "content": answer}]
            text = ""
        if t.kind == "read":
            text += read
        elif t.kind == "block":
            text += "Block release if any check is No. Should release be blocked? Answer Yes or No."
        else:
            text += (f"Choose the action for input {pos}. Keep a valid input. "
                     "Swap an invalid input for a verified valid replacement. Answer Keep or Swap.")
    out.append({"role": "user", "content": text})
    labels = ("Yes", "No") if t.choices == YN else t.choices
    return out, "root ::= " + " | ".join(map(json.dumps, labels))


def valid(t, x):
    return type(x) is str and x in t.choices


CALLS = 6*(16*4 + 5*2 + 4*2*4 + len(CONTROLS))
