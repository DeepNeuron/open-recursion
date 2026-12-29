"""Post-registration attacks on the two models. Deterministic and offline."""
from collections import Counter
from fractions import Fraction
from itertools import combinations, product
import json

from audit import load
from direct import gross
from freeze import BALANCED, PAIRS, same, evidence
from reveal import TRIPLES, inside
from valence import choose, infer


def travel(word):
    # Two reversible updates. X and Y flip separate public coordinates.
    x = y = z = 0
    for move in word:
        if move == "X":
            x ^= 1
            z = (1, 0, 2)[z]
        elif move == "Y":
            y ^= 1
            z = (0, 2, 1)[z]
        else:
            raise ValueError(move)
    if x or y:
        raise ValueError("open path")
    return z


def profile(v):
    live = infer(lambda d, s: choose(v, d, s, True))
    sham = infer(lambda d, s: choose(v, d, s, False))
    assert sham == "unresolved"
    return live


def reset():
    result = {}
    for word in ("XXYY", "XYXY", "YXYX"):
        z = travel(word)
        # Response to a binary probe of the transported state.
        response = int(z != 0)
        # A base-only and a parity-only null both predict zero on closed paths.
        # A richer hidden-state predictor tracks z and predicts exactly.
        base, parity, enriched = 0, len(word) % 2, int(travel(word) != 0)
        assert response == enriched
        results = {}
        for name, policy in (("coupled", (0, 2, -2)), ("fixed", (2, 2, 2)),
                             ("neutral", (0, 0, 0))):
            results[name] = [profile(policy[i]) for i in (z, 0, z)]
        result[word] = dict(z=z, response=response, forecasts=[base, parity, enriched],
                            before_reset_restore=results)
    assert result["XYXY"]["before_reset_restore"]["coupled"] == [
        "approach", "unresolved", "approach"]
    assert result["YXYX"]["before_reset_restore"]["coupled"] == [
        "avoid", "unresolved", "avoid"]
    return result


def generalization():
    frozen, tasks = load()
    # Check the upstream inference independently via a signed agreement sum.
    vectors = {m: tuple(1 if same(m, i, j) else -1 for i, j in PAIRS)
               for m in BALANCED}
    possible = [sum(a != b for a, b in zip(vectors[m], vectors[n], strict=True))
                for m, n in combinations(BALANCED, 2)]
    assert min(possible) == 12
    unique = lower = recovered = 0
    histogram = Counter()
    for idx, row in enumerate(frozen):
        z = BALANCED[idx // 8]
        old = evidence(z, idx % 8)
        signs = {(i, j): 1 if y else -1 for i, j, y in old}
        scores = {m: sum(s*signs[p] for s, p in zip(v, PAIRS, strict=True))
                  for m, v in vectors.items()}
        winners = {m for m in scores if scores[m] == max(scores.values())}
        assert min(winners) == row[-1]
        unique += len(winners) == 1
        if scores[z] > 28 - 2*6:
            lower += 1
            assert winners == {z}
        recovered += row[-1] == z
        histogram[sum(inside(t, row[-1]) and inside(t, z) for t in TRIPLES)] += 1

    # Stronger fixed baseline selected with hindsight on the entire panel.
    best = max((sum(gross(m,k,t)-1 for k,t in tasks), m) for m in range(1,255,2))
    earned = sum(gross(row[-1],k,t)-1 for row,(k,t) in zip(frozen,tasks,strict=True))
    # With no replication cost amortization, the codebook can exceed the bit budget.
    improvement = Fraction(earned - sum(gross(255,k,t) for k,t in tasks), len(tasks))
    first_viable = next(n for n in range(1,100) if n*improvement > 6)
    return dict(min_pair_distance=min(possible), unique=unique,
                fewer_than_six_errors=lower, recovered=recovered,
                overlap_histogram=histogram, best_fixed_mask=best[1],
                best_fixed_net=str(Fraction(best[0],len(tasks))),
                learned_net=str(Fraction(earned,len(tasks))),
                first_group_size_covering_six_extra_credits=first_viable)


if __name__ == "__main__":
    print(json.dumps(dict(memory=generalization(), loop=reset()), sort_keys=True, indent=2))
