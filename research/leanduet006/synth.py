"""Independent synthesis objectives over the same specified encoding."""
from itertools import product, permutations
from pathlib import Path
from functools import lru_cache
import json
LAW=json.loads(Path('law.json').read_text())['law']
# Truth table accepted here is the two-bit LeanDuet V law.
assert LAW['gates']=={'A':['H','NOT(XOR(L,H))'],'B':['NOT(L)','NOT(H)']}
assert LAW['states'][0]==[1,0]
states=list(range(8))
bits=lambda x:(x>>2,x>>1&1,x&1)
def decode(i):
    l,r,s=bits(i)
    return 2*l+(r^s)
def embed(q,r):
    return 4*(q>>1)+2*r+(r^(q&1))
def target(q):
    l,h=divmod(q,2)
    return 2*h+(1^l^h)
B=tuple(i^5 for i in states)
start=4
def paths(A):
    trace={start:''}
    queue=[start]
    for i in queue:
        for k,j in [('A',A[i]),('B',B[i])]:
            if j not in trace:
                trace[j]=trace[i]+k
                queue.append(j)
    return trace

@lru_cache(None)
def cost(table):
    # Affine normal forms. Count XOR and NOT, without gate sharing.
    for mask in range(1,8):
        for bias in [0,1]:
            if all(y==(((x&mask).bit_count()&1)^bias) for x,y in enumerate(table)):
                return mask.bit_count()-1+bias
    return None

def candidate(A):
    if len(paths(A))!=8:return None
    rails=[tuple((x>>j)&1 for x in A) for j in (1,0)]
    r,s=map(cost,rails)
    if r is None or s is None:return None
    return (r+s,r,rails[0],rails[1])

def orbit():
    # Search arbitrary permutations, only then check compatibility.
    pool={}
    for A in permutations(states):
        if not all(decode(A[i])==target(decode(i)) for i in states):continue
        key=candidate(A)
        if key is not None:pool[key]=A
    return pool[min(pool)],len(pool)

def echo():
    # Choose one representative per new macrostate; don't inspect Orbit.
    pool={}
    for rail in product([0,1],repeat=4):
        outputs=[embed(q,rail[q]) for q in range(4)]
        A=tuple(outputs[target(decode(i))] for i in states)
        key=candidate(A)
        if key is not None:pool[key]=A
    return pool[min(pool)],len(pool)

def main():
    a1,c1=orbit()
    a2,c2=echo()
    for a in [a1,a2]:
        assert all(decode(a[i])==target(decode(i)) and decode(B[i])==3-decode(i) for i in states)
    return dict(orbit=a1,echo=a2,B=B,reachable=[paths(a1),paths(a2)],feasible=[c1,c2],
                A_image_sizes=[len(set(a1)),len(set(a2))])
if __name__=='__main__':print(json.dumps(main(),indent=2))
