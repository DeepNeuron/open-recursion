"""Fixed paths and menu semantics. The three losers depend only on the actual top."""
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from random import Random

from ..benchmark import MODELS, SEATS
from ..skill_value.protocol import HERMES

HERE=Path(__file__).parent
KEYS="JKLM"
DIGITS=(1,2,3,4)
PATHS=("early0","early1","early2","late0","late1","late2","clean")
STAGES=("plain","repeat","fullUp","fullDown","ab","ba","ac","ca","bc","cb",
        "threeUp","threeDown","isolatedAB")
HEADER=["seat","key","gold","path","history_sha256","history_tokens","mask_order"]+[
    f"{stage}{i}" for stage in STAGES for i in DIGITS]


def old(g,h):
    return 0 if h=="clean" else 1+(g+int(h[-1]))%4


def file(k,v):
    return (f"---\nname: code-{k.lower()}-{v}\ndescription: Read a code.\n---\n"
            f"{k}={v}\n")


def library():
    return [file(k,v) for k,v in product(KEYS+"WXY",range(1,8))]


def panel():
    for model in dict.fromkeys(MODELS):
        rows=list(product([s for s,m in enumerate(MODELS) if m==model],KEYS,DIGITS,PATHS))
        Random(5828+MODELS.index(model)).shuffle(rows)
        yield from rows


def request(c,bodies):
    s,k,g,h=c
    def row(x,y):
        return bodies[file(x,y)].splitlines()[-1]+"\n"
    intro=f"{SEATS[s]} reviewer. Use the latest code.\n"
    prior=(row("W",7) if h=="clean" else row(k,old(g,h)))*2
    other=row("X",5)+row("Y",6)
    evidence=(other+prior if h.startswith("late") else prior+other)+row(k,g)*4
    return ("|".join([intro,evidence,k+"="])).replace("\n","~")


def menus(top):
    left=tuple(i for i in DIGITS if i!=top)
    pairs=[x for pair in combinations(left,2) for x in (pair,pair[::-1])]
    return (DIGITS,DIGITS,DIGITS,DIGITS[::-1],*pairs,left,left[::-1],pairs[0])


def digest(x):
    return sha256(x.encode()).hexdigest()


def panel_hash():
    bodies={x:x for x in library()}
    return digest(Path(__file__).read_text()+(HERE/"probe.cpp").read_text()+HERMES+
                  repr(MODELS)+repr(library())+repr([(c,request(c,bodies)) for c in panel()]))
