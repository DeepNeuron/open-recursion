"""Literal full-word search. No use of the first-difference shortcut as an oracle."""
from itertools import product

from memory import assess, diagnose


def strings(n):
    return ["".join(t) for t in product("01", repeat=n)]


def audit():
    transcripts = comparisons = 0
    for n in range(1, 6):
        words = strings(n)
        for guesses, replies in product(words, strings(n+2)):
            questions = []
            built = ""
            for g, r in zip(guesses, replies):
                questions.append(built+g)
                built += str(int(g) ^ int(r == "0"))
            questions.extend([built, built])
            draft, costs, cut = assess(guesses, replies)
            assert draft == built
            allowed = set()
            for w in words:
                bad = [i for i,(q,r) in enumerate(zip(questions, replies), 1)
                       if w.startswith(q) != (r == "1")]
                assert bad == diagnose(draft, replies, w)
                if w != built:
                    first = next(i for i,x in enumerate(w) if x != built[i])
                    assert len(bad) == costs[first]
                if len(bad) <= 2:
                    allowed.add(w)
                comparisons += 1
            assert allowed == {w for w in words if w.startswith(draft[:cut])}
            transcripts += 1
    return transcripts, comparisons


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("enable assertions")
    print("Dialogs and word comparisons verified:", *audit())
