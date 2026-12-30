"""Replay and score the frozen panel. The reference uses integer distances."""
import json
from hashlib import sha256

if __package__:
    from . import discovery as solve
    from .experiment import HERE, A, B, FRESH, EXPONENTS, canonical, forecasts
else:
    import discovery as solve
    from experiment import HERE, A, B, FRESH, EXPONENTS, canonical, forecasts

PIN = "c9045398b239cee1753c6b1d096b5bcd623119195737d3af3a6e943cf260d7a9"


def nearest(n, d):
    # Work in integer quarter-steps from zero, with no period assumption.
    base = (1 << 52) + n
    target = 4 * base + d
    chosen = min((base, base + 1), key=lambda k: (abs(4*k - target), k % 2))
    return chosen - base


def score(frozen, actual):
    if sha256(frozen).hexdigest() != PIN:
        raise ValueError("altered commitment")
    f = json.loads(frozen)
    rows = f["seed"]["a"] + f["seed"]["b"]
    if tuple((n,d) for n,d,_ in rows) != A+B:
        raise ValueError("wrong seed")
    if canonical(forecasts(f["seed"], f["probe"][2])).encode() != frozen:
        raise ValueError("prediction replay failed")
    if set(actual) != {str(e) for e in EXPONENTS}:
        raise ValueError("wrong exponent panel")
    model = f["model"]
    bad_rows = rows + [model["query"] + [solve.DEFAULT[solve.point(*model["query"])]]]
    counterfactual = solve.models_b(bad_rows)
    if counterfactual != {solve.DEFAULT}:
        raise ValueError("corruption control not identified")
    results = {}
    for e in EXPONENTS:
        row = actual[str(e)]
        if not isinstance(row, str) or len(row) != len(FRESH) or set(row) - set("01"):
            raise ValueError("expected full binary row")
        reference = "".join(str(nearest(n, d)) for n, d in FRESH)
        default = "".join(str(int(d >= 2)) for n, d in FRESH)
        results[str(e)] = {
            key: sum(x != y for x, y in zip(prediction, row, strict=True))
            for key, prediction in (("joint", f["predictions"][str(e)]),
                                    ("integer_reference", reference), ("half_up", default))
        }
    return dict(errors_by_exponent=results, measured=len(FRESH)*len(EXPONENTS),
                seed_and_probe_reference_errors=sum(nearest(n,d) != y for n,d,y in rows + [f["probe"]]),
                totals={k: sum(r[k] for r in results.values()) for k in results["0"]},
                corrupt_probe_forces_half_up=True, corrupt_laws=sorted(solve.laws(solve.DEFAULT)))


if __name__ == "__main__":
    print(canonical(score((HERE / "forecast.json").read_bytes(),
                          json.loads((HERE / "observed.json").read_text()))), end="")
