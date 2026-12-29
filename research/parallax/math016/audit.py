"""Exact panel for PRE-3116. Run with assertions enabled."""
from fractions import Fraction as Q
import json


def walsh(values):
    """Unnormalized Walsh transform in binary-mask order."""
    out = list(values)
    stride = 1
    while stride < len(out):
        for start in range(0, len(out), 2 * stride):
            for i in range(start, start + stride):
                a, b = out[i], out[i + stride]
                out[i], out[i + stride] = a+b, a-b
        stride *= 2
    return out


def verify(blocks, signing):
    """Integer numerator with common denominator 4^blocks."""
    d = 2*blocks
    size = 1 << (2*d)
    scale = 4**blocks
    values = []
    for x in range(size):
        value = 1
        for b in range(blocks):
            i, j, k, l = [1-2*((x >> (4*b+r)) & 1) for r in range(4)]
            sign = -1 if signing >> b & 1 else 1
            value *= i*k+i*l+j*k+sign*j*l
        values.append(value)
    assert max(map(abs, values)) <= scale
    coeff = walsh(values)
    for mask, a in enumerate(coeff):
        supported = all(((mask >> (2*r)) & 3) in (1, 2) for r in range(d))
        assert abs(a) == size*int(supported)
    variance = Q(sum(v*v for v in values), size*scale**2)
    assert variance == Q(1, scale)
    plus = blocks-signing.bit_count()
    overlap_units = Q(0)
    for bit in range(2*d):
        diff = [abs(v-values[x ^ (1 << bit)]) for x, v in enumerate(values)]
        a = Q(sum(diff), size*2*scale)
        b2 = Q(sum(z*z for z in diff), size*4*scale**2)
        assert b2 == variance/2
        unit = Q(2 if not (signing >> (bit//4)) & 1 else 1, 2**plus)
        assert a*a/b2 == unit**2/2
        overlap_units += unit
    overlap2 = (overlap_units/(2*d))**2/2
    assert overlap2 == Q((blocks+plus)**2, 2*blocks**2*4**plus)
    ratio = d*d/(2*variance)
    for den in (1, 2, 4, 8):
        width = Q(1, den)
        retained = 1-(1-width)**d
        assert retained**2*overlap2 <= 4*width*ratio
    return str(overlap2)


def audit():
    rows = {str(2*b): [verify(b, signs) for signs in range(1 << b)]
            for b in (1, 2, 3)}
    return dict(cases=sum(map(len, rows.values())), overlap_squared=rows,
                discrepancies=0, widths=4)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    print(json.dumps(audit(), indent=2, sort_keys=True))
