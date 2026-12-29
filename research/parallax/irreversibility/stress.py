"""Exploratory controls. These do not enter the registered comparisons."""
from ast import literal_eval
from fractions import Fraction
import json

from direct import evaluate
from economy import HERE, evidence


def sensitivity():
    rows, draw = evidence()
    f = draw["f"]
    literal = next(line.split(" := ", 1)[1] for line in
                   (HERE / "Draw.lean").read_text().splitlines()
                   if line.startswith("def law : List Nat := "))
    assert literal_eval(literal) == list(map(int, f))
    for h, row in enumerate(rows):
        row["blind"] = ["", ""]
        row["hindsight"] = [f"{h // 8}" + f[h], ""]
    assert evaluate(rows, "blind") == (0, 0, 0)
    assert evaluate(rows, "blind", f) == (0, 0, 0)
    assert evaluate(rows, "hindsight", f) == (512, 320, 0)
    # For a blind agent both routes lose on 16 of 32 cases, as do
    # both guesses. Every randomized mixture inherits this rate.
    losses = [sum((h//8 if action < 2 else x) != action % 2
                  for h in range(16) for x in (0, 1)) for action in range(4)]
    assert losses == [16]*4

    data = json.loads((HERE / "report.json").read_text())
    means = {arm: Fraction(sum(int(v)*k for v, k in hist.items()), 32*12870)
             for arm, hist in data["net_histograms"].items()}
    assert means["option"] == means["ab_control"] < means["present"]
    for arm, v in sorted(means.items()):
        print(arm, v)
    # On this law delay destroys the value of the read. With a deadline
    # known beforehand, don't buy a late read. A sunk failed call is worse.
    for price in range(8):
        gross, net, reads = evaluate(rows, "dormant", f, price)
        assert (gross, net, reads) == ((512, 32*(10-price), 32)
                                       if price <= 6 else (0, -192, 0))
    for trials in range(1, 100):
        for arrivals in range(trials+1):
            net = 5*arrivals - 6*(trials-arrivals)
            assert (net > -3*trials) == (Fraction(arrivals, trials) > Fraction(3,11))
            assert (net > 0) == (Fraction(arrivals, trials) > Fraction(6,11))


if __name__ == "__main__":
    sensitivity()
