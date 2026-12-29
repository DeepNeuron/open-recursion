"""Alternative witnesses. No imports from the grouping implementation."""
from fractions import Fraction as Q
from itertools import product


def rival_mask(a,b,c,n):
    """For each plan try a primitive, target-changing move in either direction."""
    def blocked(i,j,k):
        return not ((a+i<=n and b>=j and c+k<=n) or
                    (a>=i and b+j<=n and c>=k))
    # Single probes allow adjacent radix carries between a,b or b,c.
    # A nonzero target difference between b,c is given by 16*(16-r).
    bits = [blocked(r,1,0) and blocked(0,r,1) for r in (1,4,9)]
    bits.extend(blocked(i,j,1) for i,j in [(4,5),(9,10),(36,13)])
    return sum(int(b)<<i for i,b in enumerate(bits))


def check_all(masks,n=90):
    if len(masks)!=(n+1)**3:
        raise ValueError("box size")
    for row,(a,b,c) in enumerate(product(range(n+1),repeat=3)):
        if masks[row]!=rival_mask(a,b,c,n):
            raise ValueError((a,b,c,masks[row]))


def possible_deltas(radius):
    """Invert all integer reading differences for a shared sensor transcript."""
    out = {}
    for u,v,w in product(range(-2*radius,2*radius+1),repeat=3):
        slope = Q(v-u,3)
        c = (Q(w-v,5)-slope)/8
        b = slope-5*c
        a = u-b-c
        if all(t.denominator==1 and abs(t)<=90 for t in (a,b,c)):
            out[u,v,w] = (int(a),int(b),int(c))
    return out


def derivative_range(law):
    """Exact min and max of 15 times the flux derivative over z=d² in [0,16]."""
    a,b,c = law
    z = [0,16]
    if c and 0 < (vertex := Q(-3*b,10*c)) < 16:
        z.append(vertex)
    vals = [a+3*b*t+5*c*t*t for t in z]
    return min(vals), max(vals)


def ring_step(state,law):
    a,b,c = law
    out = list(map(Q,state))
    for i in range(4):
        j = (i+1)%4
        d = state[i]-state[j]
        q = Q(d*(a+b*d*d+c*d**4), 15*16384)
        out[i]-=q
        out[j]+=q
    return tuple(out)


def decode(u,v,w):
    """Round exact rational readings. Ties cannot occur at radius one."""
    h = (w-v+2)//5
    c = (3*h-(v-u)+12)//24
    b = h-13*c
    return u+15*b+255*c
