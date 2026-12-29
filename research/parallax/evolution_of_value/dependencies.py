"""Exploratory extension. Resource constraints are fictional accounting units."""
from collections import Counter
from itertools import product
import json
import panel


def study():
    # A matched transfer and three single-attribute service losses.
    # The last transfer improves every service attribute.
    targets = {
        "identical_service": ((6, 9, 8, 6), (6, 9, 8, 6)),
        "contract_loss": ((12, 6, 9, 12), (3, 6, 9, 3)),
        "breadth_loss": ((0, 3, 5, 12), (0, 0, 0, 0)),
        "novelty_loss": ((6, 9, 8, 6), (0, 3, 5, 0)),
        "better_successor": ((3, 3, 3, 3), (12, 6, 9, 8)),
    }
    # Supply and paid tenant status are separate from the site's economic
    # decision to run next period. Continue at break-even by convention.
    worlds = []
    for power, bill, local, revenue, support, rate in product(
            (0, 1), (0, 1), (0, 1), (4, 8), (0, 4), (1, 2)):
        margin = revenue+support-(2+4*rate)
        effective = bool(power and bill and local and margin >= 0)
        worlds.append((power, bill, local, revenue, support, rate, margin, effective))
    panel_rows = {}
    for case, (incumbent, successor) in targets.items():
        live = panel.features(0, incumbent)
        backup = panel.features(1, successor)
        def change(w):
            return sum(w[k]*(live[k]-backup[k]) for k in range(4))
        pure = {axis: change([int(k == i) for k in range(4)]) > 1
                for i, axis in enumerate(panel.AXES)}
        verdict = Counter()
        for weights in panel.MIXES:
            verdict["buy" if change(weights) > 1 else "tie" if change(weights) == 1
                    else "decline"] += 1
        panel_rows[case] = dict(live=live, backup=backup,
                                pure_when_effective=pure, mixtures=dict(verdict))
    assert all(sum(v["mixtures"].values()) == 84 for v in panel_rows.values())
    return dict(worlds=len(worlds), supported=sum(w[-1] for w in worlds),
                false_positives_ignoring_economics=sum(
                    all(w[:3]) and not w[-1] for w in worlds),
                economics=[dict(revenue=r, subsidy=s, unit_cost=c, margin=m, effective=ok)
                           for p, b, l, r, s, c, m, ok in worlds if p and b and l],
                transfer=panel_rows)


if __name__ == "__main__":
    print(json.dumps(study(), indent=2))
