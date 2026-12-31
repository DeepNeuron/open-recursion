"""Separate finite checks. No external libraries, sampling or network calls."""
from collections import Counter, deque
from itertools import product, permutations, combinations
from pathlib import Path
import json
from synth import bits,decode,embed,main as synth

I=tuple(range(8))
def find(left,right):
    # Shortest terminal-output counterexample, or None on exhaustion.
    todo=deque([(4,4,'')])
    visited=set()
    while todo:
        x,y,w=todo.popleft()
        if (x,y) in visited:continue
        visited.add((x,y))
        if (x<4)!=(y<4):return w
        for k in left:todo.append((left[k][x],right[k][y],w+k))
    return None

def canon(m):
    # Relabel states by where they first appear in shortlex order.
    q=[4]
    for x in q:
        for k in 'AB':
            if m[k][x] not in q:q.append(m[k][x])
    assert len(q)==8
    return tuple((int(x>=4),q.index(m['A'][x]),q.index(m['B'][x])) for x in q)

def blocks(m):
    classes=[x//4 for x in I]
    while True:
        signatures=[(classes[x],*(classes[m[k][x]] for k in m)) for x in I]
        new=[signatures.index(z) for z in signatures]
        if new==classes:break
        classes=new
    return sorted([i for i in I if classes[i]==c] for c in set(classes))

def panel_min():
    # A preparation is an edge connecting one Orbit to one Echo state.
    # Four disjoint possible edges per observable pair of bits. Test all
    # subsets of a single square against all four-valued output labelings.
    edges=list(product(range(2),range(2,4)))
    valid=[]
    for k in range(5):
        count=0
        for sub in combinations(edges,k):
            if all(len(set(labels))==1 or any(labels[i]!=labels[j] for i,j in sub)
                   for labels in product(range(4),repeat=4)):count+=1
        valid.append(count)
    assert valid==[0,0,0,4,1]
    return 4*next(i for i,x in enumerate(valid) if x)

def audit():
    get=lambda file:json.loads(Path(file).read_text())
    m=get('machines.json')
    assert m==json.loads(json.dumps(synth()))
    X={'A':tuple(m['orbit']),'B':tuple(m['B'])}
    Y={'A':tuple(m['echo']),'B':tuple(m['B'])}
    for i in I:
        l,r,s=bits(i)
        assert bits(X['A'][i])==(r^s,s,1^l^r)
        assert bits(Y['A'][i])==(r^s,r^s,1^l)
        assert bits(X['B'][i])==(1^l,r,1^s)
    assert find(X,Y) is None and canon(X)!=canon(Y)
    assert blocks(X)==blocks(Y)==[[0,3],[1,2],[4,7],[5,6]]
    a=0
    for p in permutations(I):
        if all(p[X[k][i]]==Y[k][p[i]] for k in X for i in I):a+=1
    assert a==0
    census=get('census.json')
    assert sum(census['common'].values())==8**8 and census['common']['blind']==16**4
    assert sum(census['paired_hidden'].values())==256**2 and census['paired_hidden']['blind']==2**2*2**8
    assert census['mismatches']==[0,0]
    def check(c,d):
        w=find(dict(X,C=c),dict(Y,C=d))
        return 'blind' if w is None else str(len(w))
    hist=Counter(check(p,p) for p in permutations(I))
    assert hist==census['permutations'] and hist['blind']==24*16
    hidden=[tuple((x&4)+p[x%4] for x in I) for p in product(range(4),repeat=4)]
    assert Counter(check(p,q) for p in hidden for q in hidden)==census['paired_hidden']
    gate=lambda f:tuple(4*l+2*r+s for l,r,s in (f(*bits(i)) for i in I))
    probes={
        'flip R':gate(lambda l,r,s:(l,r^1,s)),
        'flip S':gate(lambda l,r,s:(l,r,s^1)),
        'swap':gate(lambda l,r,s:(l,s,r)),
        'couple':gate(lambda l,r,s:(l,r^s,s)),
        'gated':gate(lambda l,r,s:(l,r,s^(l&r))),
        'write R=0':gate(lambda l,r,s:(l,0,s)),
    }
    words={k:find(dict(X,C=p),dict(Y,C=p)) for k,p in probes.items()}
    assert list(words.values())==[None,None,None,'BAACA','ABAACA','BAACA']
    assert all(find(dict(X,C=p),dict(Y,C=p)) is None for p in (I,*list(probes.values())[:3]))
    assert find(dict(X,**probes_as_keys(probes)),dict(Y,**probes_as_keys(probes))) is None
    # Uncalibrated operation. Vary the wiring within each old class while
    # preserving the reset. The experiment may give a different answer.
    c=probes['couple']
    outcomes=Counter()
    for flags in product(range(2),repeat=4):
        if flags[decode(4)]:continue
        perm=tuple(embed(decode(x),bits(x)[1]^flags[decode(x)]) for x in I)
        relabeled={k:tuple(perm[t[perm[x]]] for x in I) for k,t in Y.items()}
        assert canon(relabeled)==canon(Y) and find(X,relabeled) is None
        assert find(dict(Y,C=c),dict(relabeled,C=tuple(perm[c[perm[x]]] for x in I))) is None
        x=4
        for k in 'BAACA':x=(c if k=='C' else relabeled[k])[x]
        outcomes[x//4]+=1
    assert outcomes=={0:4,1:4}
    return dict(old_blocks=blocks(X),relabelings_checked=40320,conjugacies=a,
                minimal_panel_preparations=panel_min(),probes=words,
                hidden_controls=Counter(check(p,p) for p in hidden),
                hidden_permutations=Counter(check(p,p) for p in hidden if len(set(p))==8),
                uncalibrated_echo_BAACA=outcomes)

def probes_as_keys(probes):
    return dict(F=probes['flip R'],G=probes['flip S'],S=probes['swap'])

if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    print(json.dumps(audit(),indent=2,sort_keys=True))
