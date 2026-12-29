"""Trace one frozen proposal through every report and menu rotation."""
import argparse

from .score import RAW, TRI, decode, oracle, outcome, p


def trace(seat, key, arm):
    s = p.SEATS.index(seat)
    c = next((c for c in p.cases() if (c.seat, c.key) == (s, key)), None)
    if c is None:
        raise ValueError("no eligible case for that seat and label")
    v = decode(RAW)[p.ARMS.index(arm)]
    partner, target = oracle(c)
    print(f"{seat} / {key} / {arm}")
    print(f"F={c.old[0]} P={c.old[1]} G={c.g}   known {p.SITES[c.i]}   plan {p.SITES[c.b]}")
    print(p.verify(c)[1].strip())
    print(f"Exact collision report = {p.REPORTS[partner]}    minimum edit = {c.menu[target]}")
    print("Decoded audit across three codes")
    print(" / ".join(p.REPORTS[v[s, key, "audit", r]] for r in TRI))
    print("Decoded edits across three codes")
    for j, label in enumerate((*p.REPORTS, "worked")):
        edits = [c.menu[v[s, key, f"act{j}", r]] for r in TRI]
        print(f"{label:>8}    " + " / ".join(edits))
    row = outcome(c, v)
    print(f"Correct actions    own {row['ordinary']}/9    "
          f"corrected {row['corrected']}/3    worked {row['worked']}/3")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seat", choices=p.SEATS, default="tape")
    parser.add_argument("--case", choices=("own1", "own2", "valid", "near"), default="own2")
    parser.add_argument("--arm", choices=p.ARMS, default="four")
    args = parser.parse_args()
    trace(args.seat, args.case, args.arm)
