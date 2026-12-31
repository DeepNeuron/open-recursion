"""The solver sees labelled successful transitions and integer sensor readings."""
from fractions import Fraction
from itertools import combinations, product


def features(u, v):
    return (u, v, u*u, u*v, v*v)


def apply(coef, point):
    return sum(a*b for a,b in zip(coef, features(*point), strict=True))


def search(rows):
    """Coefficient-first search, rejecting on the first inconsistent effect."""
    deltas = []
    for cmd, u,v,r,s,bit in rows:
        if bit != 1 or cmd not in ("A","B","C"):
            raise ValueError("expected successful calibration transitions")
        deltas.append((cmd, *(a-b for a,b in zip(features(u,v),features(r,s),strict=True))))
    found = {}
    for coeff in product(range(-5,6), repeat=5):
        a,b,c,d,e = coeff
        signatures = {}
        for cmd,p,q,r,s,t in deltas:
            delta = a*p+b*q+c*r+d*s+e*t
            if delta not in (0,1) or signatures.setdefault(cmd,delta) != delta:
                break
        else:
            if any(signatures.values()) and all(
                min(apply(coeff,(u,v)),apply(coeff,(r,s))) >= 0 for _,u,v,r,s,_ in rows
            ):
                found[coeff] = signatures
    return found


def inverse(rows):
    """Signature-first construction with rational row reduction on raw readings."""
    names = sorted({row[0] for row in rows})
    matrix = []
    for cmd, u,v,r,s,bit in rows:
        if bit != 1:
            raise ValueError("unexpected miss")
        matrix.append(list(map(Fraction, [u-r,v-s,(u-r)*(u+r),u*v-r*s,(v-s)*(v+s)]
                              + [int(cmd == x) for x in names])))
    for j in range(5):
        i = next((i for i in range(j,len(matrix)) if matrix[i][j]),None)
        if i is None:
            raise ValueError("underdetermined coefficient system")
        matrix[i],matrix[j] = matrix[j],matrix[i]
        matrix[j] = [x/matrix[j][j] for x in matrix[j]]
        for i, row in enumerate(matrix):
            if i != j:
                matrix[i] = [x-row[j]*y for x,y in zip(row,matrix[j],strict=True)]
    found = {}
    for bits in product((0,1), repeat=len(names)):
        if not any(bits):
            continue
        rhs = [sum(x*y for x,y in zip(row[5:],bits,strict=True)) for row in matrix]
        if any(rhs[5:]) or any(abs(x)>5 or x.denominator!=1 for x in rhs[:5]):
            continue
        a,b,c,d,e = coef = tuple(map(int,rhs[:5]))
        if all(a*x+b*y+c*x*x+d*x*y+e*y*y >= 0 for _,u,v,r,s,_ in rows
               for x,y in ((u,v),(r,s))):
            found[coef] = dict(zip(names,bits,strict=True))
    return found


def covers(found, names):
    for n in range(1,len(found)+1):
        hits = [choice for choice in combinations(sorted(found),n)
                if all(any(found[f][cmd] for f in choice) for cmd in names)]
        if hits:
            return hits
    return []


def fit(rows):
    found = search(rows)
    if found != inverse(rows):
        raise ValueError("construction disagreement")
    names = sorted({row[0] for row in rows})
    return {"commands":names,
            "channels":[dict(coeff=c,effect=found[c]) for c in sorted(found)],
            "minimum":covers(found,names),
            "affine":covers({k:v for k,v in found.items() if not any(k[2:])},names)}


def learn(left, right):
    return {k:fit(rows) for k,rows in [("left",left),("right",right),("joint",left+right)]}


def predict(channels, point, commands, law="independent"):
    """Consume only the next symbol. No lengths, future symbols or meter access."""
    state = [apply(c["coeff"],point) for c in channels]
    if any(x < 0 for x in state):
        raise ValueError("negative start")
    pool = sum(state)
    for cmd in commands:
        effect = [c["effect"][cmd] for c in channels]
        proposed = [i for i,x in enumerate(effect) if x]
        live = [i for i in proposed if state[i] > int(law=="reserve")]
        if law == "always":
            yield "1"
        elif law == "pooled":
            yield str(int(pool>0))
            pool = max(0,pool-1)
        elif law in ("independent","atomic","reserve"):
            if law == "atomic" and live != proposed:
                live = []
            for i in live:
                state[i] -= 1
            yield str(int(bool(live)))
        else:
            raise ValueError("unknown law")
