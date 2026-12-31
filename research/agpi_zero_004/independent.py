"""Separate same-author implementation. No imports from the questioner or scorer."""
import csv
import json
from itertools import product
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
PAIRS = list(zip(f"{93378399:032b}"[::-1], f"{840665463:032b}"[::-1]))
TARGET = f"{934043862:032b}"[::-1]


def verify_archive():
    data = json.loads((HERE / "report.json").read_text())
    with (HERE.parent / "agpi_zero_002" / "frozen.csv").open() as f:
        rows = [r["table"] for r in csv.DictReader(f)]
    assert len(rows) == 152 and len(set(rows)) == 107
    assert set(data["records"]) == set(rows)
    # Any draft inversion leaves a permanently wrong first differing bit.
    # A release with f>0 requires inverting every final check and f-k draft replies.
    def counts(k, f):
        total = comb(32+k, f)
        silent = 1 if f == 0 else (comb(32, f-k) if f > k else 0)
        return [total, total-silent, silent, silent if f else 0, total-silent]

    expected = {f"{k}/{f}": counts(k, f) for k in range(3) for f in range(3)}
    assert all(rec == expected for rec in data["records"].values())
    for field, size in (("fits", 152), ("distinct", 107)):
        assert data[field] == {s: [size*x for x in v] for s, v in expected.items()}
    assert data["triples"] == counts(2, 3)
    # Rebuild a full dialogue against a consistently different teacher.
    alternative = TARGET[:-1]+"1"
    assert int(alternative[::-1], 2) == data["alternative"]
    table = "01100110100101101001011010011001"
    questions = []
    h = "000"
    for i, (x, y) in enumerate(PAIRS):
        questions.append(alternative[:i]+table[int(h+x+y, 2)])
        h = x+y+alternative[i]
    questions.extend([alternative]*2)
    replay = [[len(q), int(q[::-1], 2), alternative.startswith(q)] for q in questions]
    assert replay == data["identical_trace"]
    assert [i for i, q in enumerate(questions, 1)
            if TARGET.startswith(q) != alternative.startswith(q)] == [32, 33, 34]


def brute():
    # Enumerate possible hidden words for each transcript in time order.
    # A reply is true iff the entire proposed prefix agrees with that word.
    transcripts = comparisons = 0
    for n in range(1, 6):
        words = list(product((0, 1), repeat=n))
        for guesses, answers in product(words, repeat=2):
            proposed = []
            draft = ()
            for g, reply in zip(guesses, answers):
                proposed.append(draft+(g,))
                draft += (g if reply else 1-g,)
            costs = {w: sum((w[:i] == q) != a for i, (q, a) in
                            enumerate(zip(proposed, answers), 1)) for w in words}
            for k in range(4):
                for seals in product((0, 1), repeat=k):
                    minimum = min(c + sum((w == draft) != r for r in seals)
                                  for w, c in costs.items())
                    assert minimum == min(seals.count(0), 1+seals.count(1))
                    transcripts += 1
                    comparisons += len(words)
    print(f"{transcripts} small transcripts, {comparisons} world comparisons.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    verify_archive()
    brute()
    print("Archive counts, triple control and indistinguishable worlds verified.")
