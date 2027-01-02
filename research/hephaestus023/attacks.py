"""Exploratory attacks and a finite-sample cost certificate."""
from fractions import Fraction
from itertools import permutations
import json
from pathlib import Path

from .audit import CROSS, PAIRS, dot, raw_law, support
from .design import readout
from .machines import ROWS, machine


def drift(controls, suite):
    # For each announced word, try a nonidentity permutation coupling
    # of two uniform marginals that is exactly admissible under the null.
    result = {}
    for word in suite:
        old = support(controls, word)
        for pi in permutations(range(3)):
            if pi != (0, 1, 2) and set(enumerate(pi)) <= old:
                result[word] = pi
                break
    return result if len(result) == len(suite) else None


def costs(plan, decoder):
    """A fixed threshold for the primary experiment. Variances in score units."""
    word, = plan["suite"]
    score = readout(plan["masks"][word], decoder)
    moments = tuple(x*x for x in score)
    old = [raw_law(ROWS[i], ROWS[j]) for i, j in support(machine(plan["seed"]), word)]
    assert all(dot(p, score) == 0 for p in old)
    worst = max(Fraction(dot(p, moments), 256) for p in old)
    target = raw_law((5, 3, 3, 5), (5, 3, 3, 5))
    mean = Fraction(dot(target, score), 256)
    variance = Fraction(dot(target, moments), 256) - mean**2
    n = 250_000
    threshold = Fraction(1, 4)
    assert mean > threshold
    return dict(trials=n, threshold=str(threshold), old_second=str(worst),
                alternative_mean=str(mean), alternative_variance=str(variance),
                false_alarm_upper=str(worst/(n*threshold**2)),
                miss_upper=str(variance/(n*(mean-threshold)**2)))


def attacks():
    lock = json.loads(Path(__file__).with_name("plans.json").read_text())
    plans = lock["plans"]
    switching = [drift(machine(p["seed"]), p["suite"]) for p in plans]
    # If two rows coincide, every word admits the diagonal mimic.
    alias = (ROWS[0], ROWS[0], ROWS[2])
    collisions = [(i, j) for i, j in PAIRS if (i, j) in CROSS
                  and raw_law(alias[i], alias[j]) == raw_law(alias[i], alias[i])]
    return dict(uniform_marginal_escapes=sum(bool(x) for x in switching),
                seed2=switching[2], alias_collisions=collisions,
                primary=costs(plans[0], lock["decoder"]))


if __name__ == "__main__":
    print(json.dumps(attacks(), indent=2, sort_keys=True))
