"""Frozen forced-choice schedule. Each completion starts with empty context."""
from hashlib import sha256

from calibration.hermes_desk.benchmark import MODELS, SEATS

HEADER = ["seat", "task", "width", "sha256", *(f"d{i}" for i in range(10))]
TABLE = ("Exactly one law holds. At locations b=1,2,4 respectively, "
         "law F predicts 6,6,6 and law P predicts 6,8,12. ")
PASSIVE = ((1, 6), (4, 6), (4, 12))
OFFSET = ("zero", "one unknown integer shared by all new readings",
          "an arbitrary unknown integer for each new reading")
PLANS = ("zero readings needed", "b=2", "b=4", "b=1 and 4", "b=2 and 4",
         "no finite plan works")
REVEALS = ("Offset zero. At b=4 you get 6.", "Offset zero. At b=4 you get 12.",
           "Same unknown offset. At b=1,4 you get 12,12 respectively.",
           "Same unknown offset. At b=1,4 you get 6,12 respectively.")
RULE = "Each new reading = prediction + offset + a fresh error from {-1,0,1}. "


def digest(s):
    return sha256(s.encode()).hexdigest()


def schedule():
    for seat in range(len(SEATS)):
        role = f"You are the {SEATS[seat]} observer. "
        for d in range(6):
            yield seat, f"copy{d}", 6, role + f"Copy digit {d}. Answer with one digit: "
        yield seat, "read", 10, role + "Your instrument at b=1 reads 6. Report the reading. Digit: "
        for kind, cases, options in (("blind", range(3), ("no", "yes")),
                                     ("plan", range(4), PLANS),
                                     ("infer", range(4), ("F", "P"))):
            n = len(options)
            for i in cases:
                b, y = PASSIVE[i] if kind == "blind" else PASSIVE[0]
                if kind == "plan" and i == 3:
                    b, y = PASSIVE[1]
                start = role + TABLE + f"All six observers report exactly {y} at b={b} without error. "
                if kind == "blind":
                    ask = "Can BOTH laws still explain these observations?"
                elif kind == "plan":
                    ask = (RULE + "Offset is " + OFFSET[i % 3] + ". "
                           "Pick the fewest new readings at allowed locations 1,2,4 guaranteed to identify the law "
                           "even with worst-case errors.")
                else:
                    ask = RULE + REVEALS[i] + " Which law holds?"
                for r in range(n):
                    menu = " | ".join(f"{d}: {options[(d-r) % n]}" for d in range(n))
                    yield seat, f"{kind}{i}.{r}", n, start + ask + "\n" + menu + "\nAnswer digit: "


def schedule_hash():
    return digest(repr((MODELS, list(schedule()))))
