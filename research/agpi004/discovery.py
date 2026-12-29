"""Exact coordinate search. The fitting procedure sees only B,C,D."""
from collections import Counter
from itertools import product
import json

GAINS = range(9,25)
SHAPES = tuple(product((2,3), range(1,7)))
WORLD = tuple((b,p,k) for b in GAINS for p,k in SHAPES)
CUBICS = tuple(product(range(-6,7),repeat=3))


def step(b,p,k,x,v):
    return 2*x, b*v + (b-2**p)*k*x**p


def measure(world):
    return tuple(step(*world,x,v)[1] for x,v in ((0,1),(1,0),(2,0)))


def q(poly,x):
    a,d,e = poly
    return x*(a+x*(d+x*e))


def predict(poly,b,x,v):
    """Apply the diagonal map in the new coordinates and then invert."""
    return b*(v+q(poly,x))-q(poly,2*x)


def fit(readings):
    b,c,d = readings
    return [poly for poly in CUBICS
            if predict(poly,b,1,0)==c and predict(poly,b,2,0)==d]


def identify(readings):
    """Independent inversion using the declared one-power family."""
    b,c,d = readings
    if b not in GAINS or c<=0 or d not in (4*c,8*c):
        raise ValueError("outside family")
    p = 2 if d==4*c else 3
    k,r = divmod(c,b-2**p)
    if r or (p,k) not in SHAPES:
        raise ValueError("invalid shear")
    return p,k


def coeff(p,k):
    return (0,k,0) if p==2 else (0,0,k)


def census():
    histogram, ambiguous = Counter(), Counter()
    spurious = trajectories = transfers = cross_checks = 0
    for w in WORLD:
        b,p,k = w
        obs = measure(w)
        matches = fit(obs)
        truth = coeff(*identify(obs))
        if truth!=coeff(p,k) or truth not in matches:
            raise ValueError(("inversion",w))
        histogram[len(matches)]+=1
        if len(matches)>1:
            ambiguous[b]+=1
        for h in matches:
            if h==truth:
                continue
            spurious+=1
            if predict(h,b,3,1)==step(*w,3,1)[1]:
                raise ValueError(("surviving alias",w,h))
        for gain in GAINS:
            if predict(truth,gain,3,1)!=step(gain,p,k,3,1)[1]:
                raise ValueError(("transfer",w,gain))
            transfers+=1
            # Post-registration two_gain test, separate from the frozen cost.
            if gain!=b:
                extra = step(gain,p,k,1,0)[1]
                if [h for h in matches if predict(h,gain,1,0)==extra]!=[truth]:
                    raise ValueError(("two gains",w,gain))
                cross_checks+=1
            for x0,v0 in product((-2,0,3),(-1,1)):
                x,v = x0,v0
                z = v+q(truth,x)
                for _ in range(5):
                    x,v = step(gain,p,k,x,v)
                    z *= gain
                    if v != z-q(truth,x):
                        raise ValueError(("iteration",w,gain,x,v))
                trajectories+=1
    return dict(histogram=dict(sorted(histogram.items())), ambiguous_by_gain=dict(ambiguous),
                spurious=spurious, transfers=transfers, five_step_trajectories=trajectories,
                posthoc_two_gain_checks=cross_checks)


if __name__=="__main__":
    print(json.dumps(census(),indent=2))
