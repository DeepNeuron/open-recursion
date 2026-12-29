"""Only the isolated prompts, in model order, go to the frozen readers."""
from hashlib import sha256
from itertools import combinations, product

from calibration.hermes_desk.benchmark import MODELS, SEATS

HEADER = ["seat", "rotation", "task", "prompt_sha256", *[f"logit{i}" for i in range(10)]]
# A candidate is (exponent, factor). Each row gives gain b and reading C.
X = (20,48)
Y = (28,72)
Z = (32,96)
ROWS = (X,Y,Z)
TRIALS = ((X,Y),(X,Z),(Y,Z),(X,Y,Z),(X,Y,(32,84)),
          (X,(28,80),Z),((20,24),Y,Z))
# All local D values on the hard triple, lowest first.
EXTRA = ((192,384),(288,1152),(768,1536))
PAIRS = tuple(combinations(range(3),2))
DECOYS = (((20,48,192),(28,96,384)),
          ((20,48,384),(32,48,384)),
          ((28,72,1152),(32,48,768)))
RULE = ("Each system has integer p in {2,3,4}, k in {1,2,3,4,5,6}. "
        "Readings C=(b-2^p)*k, D=C*2^p are exact. ")


def options(b,c):
    return [(p,k) for p in range(2,5) for k in range(1,7) if (b-2**p)*k==c]


def full(i,j):
    return (*ROWS[i],EXTRA[i][j])


def pair_tasks():
    for i,j in PAIRS:
        for u,v in product(range(2),repeat=2):
            yield f"pair{i}{j}{u}{v}",full(i,u),full(j,v)
    for t,(x,y) in enumerate(DECOYS):
        yield f"decoy{t}",x,y


def tasks(s):
    lead = f"You are {SEATS[s]}. "
    for j in range(7):
        yield 0,f"copy{j}",lead+f"Copy the digit {j}. Answer: "
    for i,j in product(range(3),range(2)):
        for field in "pk":
            yield 0,f"shape{i}{j}{field}",(
                lead+RULE+f"(b,C,D)={full(i,j)}. Give only the digit {field}. {field}=")
    for r in range(2):
        end = f" Reply {1-r} for yes or {r} for no. Answer: "
        for val in range(2):
            yield r,f"given{val}",lead+("The answer is yes." if val else "The answer is no.")+end
        for t,trial in enumerate(TRIALS):
            query = "Can one identical (p,k) explain all listed systems?"
            yield r,f"raw{t}",lead+RULE+f"Systems (b,C): {trial}. "+query+end
            sets = " | ".join(str(options(*row)) for row in trial)
            yield r,f"sets{t}",lead+f"Allowed (p,k) pairs per system: {sets}. "+query+end
            if t<3:
                yield r,f"must{t}",(lead+RULE+f"Systems (b,C): {trial}. "
                                   "Must the two systems have identical (p,k) in every "
                                   "assignment consistent with these data?"+end)
        for name,left,right in pair_tasks():
            yield r,name,(lead+RULE+f"Systems (b,C,D): {left} and {right}. "
                          "Does the same coordinate z=v+k*x^p work for both, "
                          "meaning their (p,k) are identical?"+end)


def schedule():
    for model in dict.fromkeys(MODELS):
        for s,weight in enumerate(MODELS):
            if weight==model:
                for r,t,msg in tasks(s):
                    yield s,r,t,msg


def digest(msg):
    return sha256(msg.encode()).hexdigest()


def panel_hash():
    return digest(repr((MODELS,list(schedule()))))
