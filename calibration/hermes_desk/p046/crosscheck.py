"""Emit Lean propositions for synthetic Python outputs. Takes no external data."""

from itertools import product

from .protocol import ORDERS, Visit, exact_tail, vector


def main():
    print("namespace Coevolution")
    print("example : forms =", [[int(c) for c in row] for row in ORDERS],
          ":= by decide")
    # One coordinate at a time. Lean reconstructs the marks independently.
    for bits in product((0, 1), repeat=4):
        marks = tuple((0, 0, x, 0, 0, 0, 0) for x in bits)
        score = vector(0, 3, Visit("3", 10080, True, marks))[2]
        args = " ".join("true" if x else "false" for x in bits)
        print(f"example : (mark {args}).val = {score} := by decide")
    panels = list(product((-2, 0, 1), repeat=4))
    panels.extend([
        (0,)*24, (1,)*24, (0,)*21 + (4,)*3, (0,)*12 + (1,)*12,
        (0,)*13 + (1,)*11, (0,)*18 + (8, -2, 0, -1, 4, 1),
        (0,)*19 + (8, 8, -8, -8, 0),
    ])
    for ds in panels:
        hits = exact_tail(ds) * (2 ** len(ds))
        assert hits.denominator == 1
        print(f"example : countTail {list(ds)} ({sum(ds)}) = {hits.numerator} "
              ":= by decide")
    print("end Coevolution")


if __name__ == "__main__":
    main()
