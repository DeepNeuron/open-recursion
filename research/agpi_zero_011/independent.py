"""Same-author attack using coordinate tuples, distance and explicit interventions."""
from collections import Counter
from itertools import combinations, permutations, product
import json
from pathlib import Path

WORDS = tuple(product(range(2), repeat=3))
EVENTS = range(4)


def erase(word, h):
    return word[:h] + word[h+1:]


def distance(a, b):
    return sum(x != y for x, y in zip(a, b))


def conventions():
    # One known erasure cannot collapse a pair differing in two positions.
    return [w for w in permutations(WORDS, 4)
            if all(distance(a, b) >= 2 for a, b in combinations(w, 2))]


def audit(data):
    codes = conventions()
    assert {tuple(WORDS.index(x) for x in w) for w in codes} == {
        tuple(map(int, s)) for s in data["conventions"]}
    assert all(sum(map(sum, w)) == 6 for w in codes)
    assert all(len({sum(x) % 2 for x in w}) == 1 for w in codes)
    # Count all private label assignments directly. Given a group of
    # events with identical observation, only one can be answered correctly.
    for m in data["modes"]:
        size = 2**m["bits"]
        best, writers = 10**6, 0
        for moves in product(WORDS, repeat=4):
            cost = 3*sum(map(sum, moves)) + 24*m["inspect"]
            if cost > best:
                continue
            for private in product(range(size), repeat=4):
                penalty = 0
                for h in range(3):
                    seen = set()
                    for s, w in zip(private, moves):
                        key = (s, erase(w, h)) if m["inspect"] else s
                        if key in seen:
                            penalty += 40
                        seen.add(key)
                if cost + penalty < best:
                    best, writers = cost + penalty, 0
                writers += cost + penalty == best
        assert writers == m["writers"]
        for price in (1, 4):
            assert best + 12*price*m["bits"] == m[f"cost_at_{price}"]

    for arm in data["arms"].values():
        for digits, cost, misses in arm["by_seed"]:
            table = list(map(int, digits))
            moves = [WORDS[x] for x in table[:4]]
            errors = 0
            for i, w in enumerate(moves):
                for h in range(3):
                    a, b = erase(w, 2-h)
                    errors += table[4 + h*4 + 2*a + b] != i
            assert errors == misses and 24 + 3*sum(map(sum, moves)) + 40*errors == cost
    return codes


def fresh_reader(codes):
    # Exploratory. No signal that a query is familiar or withheld. Match
    # each demo by its visible values. Guess the lowest unused event if novel.
    result = {}
    for n in range(4):
        hits = familiar = novel = total = 0
        for w, shown, h in product(codes, combinations(EVENTS, n), range(3)):
            examples = {erase(w[i], h): i for i in shown}
            fallback = min(set(EVENTS)-set(shown))
            for event in EVENTS:
                guess = examples.get(erase(w[event], h), fallback)
                total += 1
                hits += guess == event
                familiar += guess == event and event in shown
                novel += guess == event and event not in shown
        result[n] = [hits, total, familiar, novel]
    return result


def matched_transfer(data):
    # Exploratory. Readers of other successful lineages, one row per ordered
    # pair of distinct seeds. Same-code pairs are retained.
    champs = [list(map(int, g)) for g, _, e in data["arms"]["selected"]["by_seed"] if not e]
    histogram = Counter()
    for i, j in permutations(range(len(champs)), 2):
        hits = 0
        for event, s in enumerate(champs[i][:4]):
            for h in range(3):
                a, b = erase(WORDS[s], 2-h)
                hits += champs[j][4 + 4*h + 2*a + b] == event
        histogram[hits] += 1
    return dict(histogram)


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("report.json").read_text())
    codes = audit(data)
    print(json.dumps({"fresh": fresh_reader(codes), "cross_seed": matched_transfer(data)},
                     indent=2, sort_keys=True))
