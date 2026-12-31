"""An integer oscillator. Discovery sees calibration outcomes. Audit also uses an affine model."""
from itertools import combinations, product
from collections import Counter
from functools import lru_cache
import json
from pathlib import Path

ROOT = Path(__file__).parent
MENU = json.loads((ROOT/'menu.json').read_text())
CAL = [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1)]


def step(state, button, scale=1):
    x,v = state
    if button == 'R':
        return v,-x
    if button not in '+-':
        raise ValueError(button)
    return x, v + (scale if button == '+' else -scale)


def run(state, word, scale=1):
    before, after = word.split('|')
    for button in before:
        state = step(state, button, scale)
    read = state[0] ** 2
    for button in after:
        state = step(state, button, scale)
    return read, state


def words():
    for size in range(7):
        for ops in product('R+-', repeat=size):
            seq = ''.join(ops)
            for cut in range(size+1):
                yield seq[:cut]+'|'+seq[cut:]


def infer(word):
    readings = []
    for s in CAL:
        y,end = run(s, word)
        if end != s:
            return None
        readings.append(y)
    c,x,u,v,w,t = readings
    return c,(x-u)//2,(v-w)//2,(x+u)//2-c,(v+w)//2-c,t-x-v+c


def exact(word):
    # Independently propagate coefficients on (x, v, 1).
    start = ((1,0,0),(0,1,0))
    p,q = start
    for op in word:
        if op == 'R':
            p,q = q,tuple(-a for a in p)
        elif op == '|':
            a,b,c = p
        else:
            q = (q[0],q[1],q[2]+int(op+'1'))
    if (p,q) == start:
        return c*c,2*a*c,2*b*c,a*a,b*b,2*a*b


@lru_cache(None)
def library():
    book = {}
    hist = Counter()
    for w in words():
        f = infer(w)
        hist['words'] += 1
        if f is not None:
            hist['closed'] += 1
            book.setdefault(f,w)
    return book,dict(hist)


def ordered_pairs(axis=1):
    book,_ = library()
    for a,wa in book.items():
        for b,wb in book.items():
            diff = tuple(x-y for x,y in zip(a,b))
            if diff[axis] > 0 and sum(bool(t) for t in diff)==1:
                yield (len(wa)+len(wb)-2, -diff[axis], wa, wb)


def moment(seq, k):
    return sum(w*i**k for i,w in enumerate(seq))


def schedules(n,d):
    for extra in combinations(range(1,n), n//2-1):
        s = tuple(1 if j==0 or j in extra else -1 for j in range(n))
        if all(moment(s,k)==0 for k in range(d+1)):
            yield s


def design(d, axis=1):
    cost,neg,a,b = min(ordered_pairs(axis), key=lambda r:r[:2])
    for n in MENU['shots']:
        choices = list(schedules(n,d))
        if choices:
            return dict(a=a,b=b,weights=list(choices[0]),shots=n,presses=n//2*cost,
                        factor=-neg*n//2,tiedSchedules=len(choices))
    raise ValueError('unresolved')


def acquire(state, plan, scale=1):
    raw=[]
    for w in plan['weights']:
        y,state = run(state, plan['a' if w>0 else 'b'],scale)
        raw.append(y)
    return raw,state


def observed(raw,gain,drift):
    return [gain*y+sum(c*i**j for j,c in enumerate(drift)) for i,y in enumerate(raw)]


def score(values, weights):
    if len(values)!=len(weights) or any(type(v) is not int for v in values):
        return None
    return sum(a*b for a,b in zip(values,weights))


def sign(x):
    return None if x is None else (x>0)-(x<0)


def audit():
    for word in words():
        assert exact(word)==infer(word)
    book,h = library()
    result = dict(**h,readouts=len(book),pairs=len(list(ordered_pairs())),degrees=[])
    for d in MENU['degrees']:
        plan = design(d)
        stats = Counter()
        for state in product(range(-7,8),repeat=2):
            x,v = state
            raw,end = acquire(state,plan)
            assert end==state
            for drift in product((-1,0,1),repeat=d+1):
                for gain in (1,2,5):
                    reading = score(observed(raw,gain,drift),plan['weights'])
                    assert reading==gain*plan['factor']*x
                    stats['trials'] += 1
                    stats['incorrect'] += sign(x)!=sign(reading)
        result['degrees'].append(dict(degree=d,**plan,**stats))
    return result


if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
