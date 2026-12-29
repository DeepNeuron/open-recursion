"""Adaptive proposals, scored against all nonconstant Fourier coefficients.

Use exact integer or Fraction coefficients from an already bounded function.
The input can be multiplied by one common scale for comparing mass fractions.
"""
from fractions import Fraction as Q

if __package__:
    from . import orbits as o
else:
    import orbits as o


def swap_energy(coeff, i, j, phase):
    """Squared L2 error of a signed swap. Include missing mates."""
    if i == j or not (i > 0 and j > 0) or i & (i-1) or j & (j-1) or phase not in (-1,1):
        raise ValueError("need distinct bit masks and a sign")
    s = i | j
    return 2*sum(c*(c-phase*coeff.get(mask ^ s,0)) for mask,c in coeff.items()
                 if o.character(mask,s) == -1)


def triangle(coeff, i, j, k, a, b, c):
    """Close a triangle and return a bound in variance units if negative."""
    u = swap_energy(coeff,i,j,a)
    v = swap_energy(coeff,j,k,b)
    w = swap_energy(coeff,i,k,c)
    if a*b == c:
        return None
    exact = Q(w + swap_energy(coeff,i,k,-c),4)
    return dict(loss=exact, cap=Q(w+3*(2*u+v),4))


def defect(h, m):
    """Sum of within-group swap errors divided by twice the width.

    Masks differing by one replacement share exactly one deletion.
    """
    totals = {}
    diagonal = 0
    for s,c in h.items():
        j = s.bit_count()
        diagonal += j*(m-j+1)*c*c
        bits = s
        while bits:
            bit = bits & -bits
            bits ^= bit
            totals[s ^ bit] = totals.get(s ^ bit,0)+c
    return Q(diagonal-o.energy(totals),m)


def assess(coeff, variables):
    h = o.latent(coeff,variables)
    m = len(variables)
    if not h:
        return None
    D = max(s.bit_count() for s in h)
    V, keep = o.energy(coeff), o.energy(h)
    E, delta, W = V-keep, defect(h,m), o.orbit(h,m)
    if not (delta <= D*(keep-W) and keep-W <= delta):
        raise ArithmeticError("swap comparison disagrees with exact orbit")
    return dict(variables=variables, degree=D, width=m, eligible=m >= 17*D*D,
                variance=V, omitted=E, defect=delta, captured=W,
                guaranteed=max(0,V-E-delta))


def search(coeff, n):
    """Return the best eligible proposal and the best unrestricted one.

    Compare a raw orbit, parallel signed-swap folds and star forests at
    every pair threshold. Thresholds affect proposal generation only.
    """
    if n < 1 or not coeff or any(not 0 < s < 1 << n or not v for s,v in coeff.items()):
        raise ValueError("supply a nonzero spectrum with valid nonempty masks")
    bits = [1 << i for i in range(n)]
    raw = [(b,-1 if coeff.get(b,0)<0 else 1) for b in bits]
    candidates = {tuple(raw): "raw"}
    pairs = {s:v for s,v in coeff.items() if s.bit_count()==2}
    # A common relative sign is fixed by a forest. Conflicting cycles
    # or components without private bits are skipped, never certified.
    for level in sorted(set(map(abs,pairs.values())), reverse=True):
        proposal = o.star_candidate({s:v for s,v in pairs.items() if abs(v)>=level},n)
        if proposal:
            candidates[tuple(proposal)] = "star"
    # Parallel comparisons with opposite orientations give a pair loss
    # exactly, even if no pair coefficient is present.
    # Single-linkage cuts at every observed double-flip loss. Recompute
    # actual projection loss before ranking, since long paths accumulate error.
    links = {}
    for r,i in enumerate(bits):
        for j in bits[:r]:
            loss4 = swap_energy(coeff,i,j,1)+swap_energy(coeff,i,j,-1)
            links.setdefault(loss4,[]).append((i,j))
    group = {i:i for i in bits}
    for loss4 in sorted(links):
        changed = False
        for i,j in links[loss4]:
            if group[i] == group[j]:
                continue
            merged = group[i] | group[j]
            for b in bits:
                if merged & b:
                    group[b] = merged
            changed = True
        if changed:
            groups = tuple((g,-1 if coeff.get(g,0)<0 else 1)
                           for g in sorted(set(group.values())))
            candidates.setdefault(groups,"fold")
    best = eligible = None
    for variables,kind in candidates.items():
        record = assess(coeff,variables)
        if not record:
            continue
        record["kind"] = kind
        if best is None or record["captured"] > best["captured"]:
            best = record
        if record["eligible"] and (eligible is None or record["captured"] > eligible["captured"]):
            eligible = record
    return eligible,best
