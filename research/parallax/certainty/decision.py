"""Fixed-cohort and stopping examples for PRE-8273. Standard library only."""
from argparse import ArgumentParser
from fractions import Fraction as F
from functools import lru_cache
from pathlib import Path

HALF = F(1, 2)
PRICE = F(1, 20)
HAZARD = F(1, 5)
QUALITY = F(3, 4)


def prob(value):
    if type(value) not in (F, int) or not 0 <= value <= 1:
        raise ValueError("use exact probabilities in [0,1]")
    return F(value)


def reveal(k, hazard=F(1, 10)):
    if type(k) is not int or k < 0:
        raise ValueError("invalid probe count")
    reach = (1 - prob(hazard)) ** k
    accuracy = 1 - F(1, 5) * F(3, 4)**k
    return dict(accuracy=accuracy, timely=reach*accuracy, expired=1-reach,
                wrong=reach*(1-accuracy))


def solve(p, depth=1, hazard=HAZARD, price=PRICE, quality=QUALITY):
    """Return expected utility by first choice. No tie-breaking or early rounding."""
    p, h, q = map(prob, (p, hazard, quality))
    if type(price) not in (F, int) or price < 0:
        raise ValueError("use nonnegative rational cost")
    if type(depth) is not int or not 0 <= depth <= 12:
        raise ValueError("supported horizon 0..12")

    @lru_cache(None)
    def actions(a, b, n):
        # a,b are joint probability masses, so zero-mass branches need no division.
        v = {"left": a-4*b, "right": b-4*a, "decline": F(0)}
        if n:
            plus = max(actions(a*q, b*(1-q), n-1).values())
            minus = max(actions(a*(1-q), b*q, n-1).values())
            v["probe"] = (1-h)*(plus+minus) - price*(a+b)
        return v

    return actions(p, 1-p, depth)


def best(actions):
    return {key for key, value in actions.items() if value == max(actions.values())}


def band(hazard):
    """Strict one-probe interval for the registered price and signal quality."""
    survive = 1-prob(hazard)
    if survive <= F(1, 8):
        return None
    return (4*(survive+PRICE)/(7*survive), (4-survive-PRICE)/(5-7*survive/4))


def diagram():
    def xy(p, h):
        return f"{86+720*(float(p)-.5):.3f},{348-285*float(h):.3f}"

    boundaries = [band(F(i, 400)) for i in range(350)] + [(F(4, 5), F(4, 5))]
    points = " ".join(xy(boundaries[i][j], F(i, 400)) for j, seq in
                      [(0, range(351)), (1, range(350, -1, -1))] for i in seq)
    def line(field):
        return " ".join(f"{540+40*k},{348-285*float(reveal(k)[field]):.2f}" for k in range(9))

    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 930 448" role="img">',
           '<title>Optimal first action and the opportunity cost of delay</title>',
           '<rect width="930" height="448" fill="#faf9f5"/>',
           '<g font-family="Arial,sans-serif" fill="#172f42" font-size="14">',
           '<text x="38" y="34" font-size="19" font-weight="bold">One signal available</text>',
           '<text x="500" y="34" font-size="19" font-weight="bold">Fixed probe count</text>',
           '<path fill="#dedfdc" d="M86 63h216v285H86z"/>',
           '<path fill="#93c8be" d="M302 63h144v285H302z"/>',
           f'<polygon points="{points}" fill="#f3bc68"/>']
    for i in range(5):
        y = 348-285*i/4
        for x, width in [(86, 360), (540, 320)]:
            out += [f'<path d="M{x} {y}h{width}" stroke="#193b4b" stroke-opacity=".15"/>',
                    f'<text x="{x-8}" y="{y+5}" text-anchor="end">{25*i}%</text>']
    for i in range(6):
        out.append(f'<text x="{86+72*i}" y="370" text-anchor="middle">{50+10*i}%</text>')
    for i in range(9):
        out.append(f'<text x="{540+40*i}" y="370" text-anchor="middle">{i}</text>')
    out += ['<path d="M86 291H446" stroke="#193b4b" stroke-dasharray="4 4"/>',
            '<g font-weight="bold" font-size="16"><text x="132" y="167">Decline</text>',
            '<text x="364" y="167">Act</text><text x="245" y="255">Probe</text></g>',
            '<circle cx="302" cy="98.625" r="4" fill="#172f42"/>',
            '<text x="289" y="91" text-anchor="end">87.5% expiry</text>',
            '<text x="266" y="399" text-anchor="middle">Prior confidence</text>',
            '<text transform="translate(20 208) rotate(-90)" text-anchor="middle">Expiry risk per probe</text>',
            '<text x="700" y="399" text-anchor="middle">Probes before acting</text>',
            '<text x="266" y="429" text-anchor="middle">75% signal accuracy · cost 0.05 · wrong action −4</text>',
            '<text x="700" y="429" text-anchor="middle">25% reveal chance · 10% expiry per probe</text>']
    for field, color, label, y in [("accuracy", "#166c65", "Prediction accuracy", 115),
                                   ("timely", "#a34826", "Timely success", 256)]:
        out += [f'<polyline points="{line(field)}" stroke="{color}" stroke-width="3" fill="none"/>',
                f'<text x="705" y="{y}" fill="{color}" font-weight="bold">{label}</text>']
        for pair in line(field).split():
            x, y0 = pair.split(",")
            out.append(f'<circle cx="{x}" cy="{y0}" r="3.6" fill="{color}"/>')
    return "\n".join(out + ['</g></svg>', ''])


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    path = Path(__file__).with_name("phases.svg")
    if args.check:
        if path.read_text(encoding="utf-8") != diagram():
            raise SystemExit("stale phase diagram")
    else:
        path.write_text(diagram(), encoding="utf-8")
    for k in range(13):
        print(k, *(f"{float(v):.6f}" for v in reveal(k).values()))
    for k in range(4):
        print(k, solve(HALF, k))
