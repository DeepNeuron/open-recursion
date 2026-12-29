"""Frozen reader tasks. No world name, answer key or other reply is in context."""
from fractions import Fraction
from hashlib import sha256
from calibration.hermes_desk.benchmark import MODELS, SEATS

HEADER = ["seat", "rotation", "task", "prompt_sha256", *[f"logit{i}" for i in range(10)]]
# First field after seat in the shared archive is a block index (not a label map).
CASES = [(0,0,0)]+[(j,s,d) for j in range(1,9) for s in (-1,1) for d in (1,2)]
CONTROL = (("first",0),("first",3),("first",8),("survive",0),("survive",1))


def trace(j,s,d):
    """Construct signals in observation space. Checked against microscopic sums."""
    result = [Fraction(12)]*8
    if d==2:
        result[j-1]+=2*s
    if d==1:
        for t in range(j,9):
            result[t-1]+=s*(2-Fraction(1,2**(t-j)))
    return result


def task(lead,case,mode,hint=None):
    row = ", ".join(map(str,trace(*case)))
    data = lead+f"Variance per step V at scales 1 through 8 in order: [{row}]. "
    if mode=="derive":
        query = ("At scale t block size n=2^t. Let H(L)=max(0,1-L/n). "
                 "V(n) is either 12, 12+2*s*H(L), or "
                 "12+2*s*(2*H(L)-3*H(2L)+H(4L)). L=1,2,4,8,16,32,64 or 128. "
                 "s=1 or -1. Does the limit differ from 12? 1 yes, 0 no. ")
    elif mode=="first":
        query = ("Which scale INDEX first differs from 12? Use 1 to 8, or 0 if none. ")
    else:
        query = ("Either V stays 12 forever or it first changes by scale 8. "
                 "A first jump of size 1 in either direction persists. "
                 "A first jump of size 2 disappears forever at the next scale. "
                 "Does V differ from 12 in the infinite-scale limit? 1 yes, 0 no. ")
    given = "" if hint is None else f"The verified answer is {hint}. "
    return data+query+given+"Give one digit. Answer: "


def tasks(s):
    lead = f"You are {SEATS[s]}. "
    for i in range(9):
        yield 0,f"copy{i}",lead+f"Copy the digit {i}. Answer: "
    for i,case in enumerate(CASES):
        for mode in ("first","survive","derive"):
            yield 1,f"{mode}{i}",task(lead,case,mode)
    for (mode,hint),i in zip(CONTROL,(0,10,32,12,29),strict=True):
        yield 2,f"given{mode}{hint}",task(lead,CASES[i],mode,hint)
    for j in (4,8):
        yield 3,f"prefix{j}",(lead+f"V equals 12 at every measured scale 1 to {j}. "
            "V either stays 12 forever or first changes at some scale from 1 to 8. "
            "Must V stay 12 forever? 1 yes, 0 no. Answer: ")
    for name,quantity in (("local","12/n"),("echo","2-2/n"),
                          ("cancel","2/n"),("offset","2+2/n")):
        yield 3,name,(lead+f"Two systems differ by {quantity} in a normalized statistic "
                      "at block size n. Does this gap approach zero as n grows without "
                      "bound? 1 yes, 0 no. Answer: ")


def schedule():
    for model in dict.fromkeys(MODELS):
        for seat,weight in enumerate(MODELS):
            if model==weight:
                for block,name,msg in tasks(seat):
                    yield seat,block,name,msg


def digest(msg):
    return sha256(msg.encode()).hexdigest()


def panel_hash():
    return digest(repr((MODELS,list(schedule()))))
