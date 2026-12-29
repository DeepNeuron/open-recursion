"""Construct the bijection of Turturean (2026), Thm 3.1, by a finite path.
Python 3.10+. Coordinates and wings are bit masks. Run this file for checks.
There is no proven polynomial bound on the number of steps.
"""
from itertools import combinations, product
from collections import Counter

def subsets(w):
    t = w
    while True:
        yield t
        if not t:
            return
        t = (t-1) & w

def toggle_pair(a, i, j):
    a[i], a[j] = a[j], a[i]

def construct(n, wings, *, audit=False, trace=None, reads=None):
    """wings[x] = mask of prescribed coordinates. Returns (permutation, moves).
    With audit=True check both matchings are reversible at each visited edge.
    reads optionally records the wing bits inspected by the path.
    trace, if supplied, is a callback taking (move_name, stack_depth).
    """
    X = tuple(sorted(wings))
    W = tuple(wings[x] for x in X)
    index = {x:i for i,x in enumerate(X)}
    full = (1<<n)-1
    for x,w in zip(X,W):
        if not (0 <= x <= full and 0 <= w <= full and
                all(x^s in index for s in subsets(w))):
            raise ValueError("Invalid wing or vertex")
    bits = tuple(1<<j for j in range(n))
    pairs = {b: [(i,index[x^b]) for i,x in enumerate(X)
                 if not x&b and x^b in index] for b in bits}
    caps = {b:len(X)-2*len(pairs[b]) for b in bits}
    zero = (0,)*len(X)

    def step(state, red):
        # Plain states have U=None. Layered states have intermediate U,
        # first marks P, second marks Q and a stack of nonempty frames.
        stack,U,P,Y,Q = state
        y,q = list(Y),list(Q)
        if U is None:
            if red:
                for i,(x,z) in enumerate(zip(X,Y)):
                    diff = x^z
                    if diff:
                        q[i] ^= diff & -diff
                        return ((),None,None,Y,tuple(q)), "toggle"
                return None,"start"
            for b in bits:
                if sum(bool(v&b) for v in Q) <= caps[b]:
                    continue
                for i,j in pairs[b]:
                    if not (Q[i]|Q[j])&b:
                        continue
                    if (Q[i]&Q[j]&b) or not ((Y[i]^Y[j])&b):
                        toggle_pair(y,i,j)
                        q[i],q[j] = (Q[i]&b)|(Q[j]&~b), (Q[j]&b)|(Q[i]&~b)
                    else: # one mark and two different target bits
                        q[i] ^= b
                        q[j] ^= b
                    return ((),None,None,tuple(y),tuple(q)), "repair"
                raise AssertionError("Missing marked pair")
            return ((),X,zero,Y,Q), "enter"
        if red:
            for i,w in enumerate(W):
                mask = (P[i]|Q[i]) & w
                if reads is not None:
                    first = (mask & -mask) if mask else 1<<n
                    reads[i] |= (P[i]|Q[i]) & (2*first-1)
                if not mask:
                    continue
                b = mask & -mask
                u,p = list(U),list(P)
                if P[i]&Q[i]&b:
                    u[i] ^= b
                else:
                    p[i] ^= b
                    q[i] ^= b
                    u[i] = (U[i]&~b) | ((X[i] if not p[i]&b else ~Y[i])&b)
                return (stack,tuple(u),tuple(p),Y,tuple(q)), "wing"
            return None,"finish"
        seen = {}
        for j,z in enumerate(U):
            if z in seen:
                i = seen[z]
                toggle_pair(y,i,j)
                toggle_pair(q,i,j)
                return (stack,U,P,tuple(y),tuple(q)), "collision"
            seen[z] = j
        if any(P):
            order = [seen[x] for x in X]
            return (stack+((U,P),),X,zero,tuple(Y[i] for i in order),
                    tuple(Q[i] for i in order)), "push"
        if stack:
            u,p = stack[-1]
            order = [index[x] for x in u]
            return (stack[:-1],u,p,tuple(Y[i] for i in order),
                    tuple(Q[i] for i in order)), "pop"
        return ((),None,None,Y,Q), "leave"

    def check(state):
        stack,U,P,Y,Q = state
        assert sorted(Y)==list(X)
        if U is None:
            assert not stack and P is None
            U = X
        else:
            marks = list(P)+list(Q)
            for v,p in stack:
                assert any(p) and sorted(v)==list(X)
                marks.extend(p)
            for v,p in stack+((U,P),):
                assert all(z in index and not a&~w and not (x^z)&~a
                           for x,z,a,w in zip(X,v,p,W))
            for b in bits:
                assert sum(bool(v&b) for v in marks)<=caps[b]
        assert all((u^z)|q==full for u,z,q in zip(U,Y,Q))

    state = ((),None,None,X,(full,)*len(X))
    red = False
    moves = 0
    while True:
        if audit:
            check(state)
        nxt,kind = step(state,red)
        if trace:
            trace(kind,len(state[0]))
        if nxt is None:
            assert kind=="finish"
            Y = state[3]
            assert sorted(Y)==list(X)
            assert all((x^y)&w==w for x,y,w in zip(X,Y,W))
            for b in bits:
                assert sum(not (x^y)&b for x,y in zip(X,Y)) <= caps[b]
            return dict(zip(X,Y)),moves
        if audit:
            assert nxt!=state and step(nxt,red)[0]==state
        state,red,moves = nxt,not red,moves+1

def check_output(n, wings, perm):
    if set(perm)!=set(wings) or set(perm.values())!=set(wings):
        raise AssertionError("Not bijective")
    for i in range(n):
        b=1<<i
        kept=[x for x in wings if (x&b)==(perm[x]&b)]
        if any(wings[x]&b for x in kept):
            raise AssertionError("Prescribed coordinate retained")
        if len(kept)>sum((x^b) not in wings for x in wings):
            raise AssertionError("Boundary exceeded")

def examples(n,limit):
    for k in range(min(1<<n,limit)+1):
        for X in combinations(range(1<<n),k):
            A=set(X)
            choices=[[w for w in range(1<<n) if
                      all((x^s) in A for s in subsets(w))] for x in X]
            for W in product(*choices):
                yield dict(zip(X,W))

def tests():
    counts=Counter()
    def record(name,depth):
        counts[name]+=1
        counts["depth"]=max(counts["depth"],depth)
    for n,limit in [(0,1),(1,2),(2,4),(3,5)]:
        total=longest=0
        for wings in examples(n,limit):
            perm,moves=construct(n,wings,audit=True,trace=record)
            check_output(n,wings,perm)
            longest=max(longest,moves)
            total+=1
        print("n",n,"max size",limit,"cases",total,"longest",longest,flush=True)
    print(dict(counts))

def cover(n=3):
    """Exhaust the input space in classes with identical trajectories.
    Split a product of allowed wings by the bits read along one path.
    The audit calls recheck reverse edges and all state invariants.
    """
    from math import prod
    total=paths=longest=0
    for k in range((1<<n)+1):
        for X in combinations(range(1<<n),k):
            eligible=[[w for w in range(1<<n) if
                       all((x^s) in X for s in subsets(w))] for x in X]
            todo=[eligible.copy()]
            covered=0
            while todo:
                choices=todo.pop()
                rep=[opts[0] for opts in choices]
                reads=[0]*k
                perm,moves=construct(n,dict(zip(X,rep)),audit=True,reads=reads)
                paths+=1
                longest=max(longest,moves)
                for i,opts in enumerate(choices):
                    different=[w for w in opts if (w^rep[i])&reads[i]]
                    if different:
                        alt=choices.copy()
                        alt[i]=different
                        todo.append(alt)
                        choices[i]=[w for w in opts if w not in different]
                # The union of all masks in the class is a strong output
                # check. It need not be a valid wing itself.
                union={x:sum(b for b in [1<<j for j in range(n)]
                             if any(w&b for w in opts)) for x,opts in zip(X,choices)}
                check_output(n,union,perm)
                covered+=prod(map(len,choices))
            assert covered==prod(map(len,eligible))
            total+=covered
        print("size through",k,"cases",total,"paths",paths,"longest",longest,flush=True)

if __name__=="__main__":
    import sys
    if "--cover" in sys.argv:
        cover()
    else:
        tests()
