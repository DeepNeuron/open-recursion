"""Stress the stipulated proxies and the observability of service continuity."""
from fractions import Fraction as F
from itertools import combinations
from math import gcd
import json
import panel


def collision(a, b):
    # Eliminate G via equal weight sum. Two price rows have a common
    # integer null direction given by the primitive cross product.
    def coeff(pair):
        i, j = pair
        d = [panel.ROWS[i][k]-panel.ROWS[j][k] for k in range(4)]
        return [v-d[-1] for v in d[:3]]
    x, y = coeff(a), coeff(b)
    cross = [x[i-2]*y[i-1]-x[i-1]*y[i-2] for i in range(3)]
    delta = [v//gcd(*cross) for v in cross]
    delta.append(-sum(delta))
    u = [max(v, 0) for v in delta]
    v = [max(-k, 0) for k in delta]
    assert u != v and sum(u) == sum(v)
    for i, j in (a, b):
        assert panel.scores(u)[i]-panel.scores(u)[j] == panel.scores(v)[i]-panel.scores(v)[j]
    return dict(mass=sum(u), first=u, second=v)


def readout(false_success, false_failure):
    # Conditional on power, billing and placement all holding.
    # Prior is 1/2 on each handoff outcome. Values here are joint masses.
    buy, regret, paid = [], F(0), F(0)
    for failed, worked in ((1-false_success, false_failure),
                           (false_success, 1-false_failure)):
        choose = 3*failed > worked
        buy.append(choose)
        paid += (failed+worked)*choose/2
        regret += (worked if choose else 3*failed)/2
    return dict(buy_on_failure_success=buy, buy_rate=str(paid), regret=str(regret))


def menus(rows):
    # Exploratory simultaneous separation on a single four-way price menu.
    outputs = {}
    for toll in range(25):
        choices = ""
        for k in range(4):
            w = [1+2*(i == k) for i in range(4)]
            values = panel.scores(w, rows)
            fixed = tuple(sum(row)+2*row[k] for row in rows)
            assert fixed == values
            win = panel.winners((*values[:3], values[3]-toll))
            choices += win if len(win) == 1 else "?"
        outputs[str(toll)] = choices
    return outputs


def stress():
    def label(pair):
        return "".join(panel.PLANS[i] for i in pair)
    grids = {label(a)+" "+label(b): collision(a, b)
             for a, b in combinations(panel.PAIRS, 2)}
    # Replace novelty with access beyond an expanded prior repertoire.
    novelty = {}
    for count in range(4):
        prior = {0, 15, 3, 12, 5, 10}.union([6, 9, 8][:count])
        rows = tuple((*row[:3], len(set(tables)-prior))
                     for row, tables in zip(panel.ROWS, panel.TABLES, strict=True))
        novelty[str(count)] = dict(free=menus(rows)["0"], toll3=menus(rows)["3"],
                                   classes=panel.identify(rows)["classes"])
    # Prices are integers. Also check a tie-insensitive three-credit contrast.
    charges = menus(panel.ROWS)
    separating = [int(t) for t, outcomes in charges.items() if outcomes == "ABCD"]
    # Model human reports as binary symmetric channels with known reliability.
    reports = {str(q): readout(q, q) for q in (F(0), F(1, 10), F(1, 4), F(1, 3), F(1, 2))}
    # Fixed computational basis readout. Failure emits |0>, success
    # emits (3|0> + 4|1>)/5, with 0 interpreted as a failure report.
    one_shot = readout(F(0), F(3, 5)**2)
    return dict(two_pair_collisions=grids, recency_winners=charges,
                separating_D_tolls=separating, expanded_library=novelty,
                report_error=reports, illustrative_measurement=one_shot)


if __name__ == "__main__":
    print(json.dumps(stress(), indent=2))
