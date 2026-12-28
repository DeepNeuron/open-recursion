"""Fixed three-history panel. None of the post-eviction text contains a candidate digit."""
import hashlib
import itertools
from pathlib import Path
from random import Random

from ..benchmark import SEATS, MODELS
from ..skill_value.protocol import HERMES

HERE = Path(__file__).parent
KEYS = "ABCDEFGH"
PATHS = ("early0", "early1", "late0", "late1", "clean")
STAGES = ("prior", "corrected", "bare", "sham", "short", "long",
          "reset", "resetSham", "resetShort", "resetLong")
HEADER = ["seat", "key", "gold", "path", "request", "cut", "retained",
          "sham_tokens", "short_tokens", "long_tokens"] + [
              f"{stage}{i}" for stage in STAGES for i in (1,2,3)]
BRIDGE = " Done. Saved. Confirmed.\n"


def row(key, value):
    return f"{key}={value}\n"


def file(key, value):
    return (f"---\nname: code-{key.lower()}-{value}\ndescription: Read a code.\n---\n"
            + row(key, value))


def library():
    return [file(k, v) for k in KEYS+"WXYZ" for v in range(1,7)]


def old(gold, path):
    return 0 if path == "clean" else 1 + (gold + int(path[-1])) % 3


def panel():
    for model in dict.fromkeys(MODELS):
        rows = list(itertools.product([s for s,m in enumerate(MODELS) if m==model],
                                      KEYS, (1,2,3), PATHS))
        Random(5827+MODELS.index(model)).shuffle(rows)
        yield from rows


def request(c, bodies):
    s,k,g,h = c
    def record(x,y):
        return bodies[file(x,y)].splitlines()[-1]+"\n"
    intro = f"{SEATS[s]} reviewer. Use the latest code.\n"
    candidate = record("W",6) if h=="clean" else record(k,old(g,h))
    filler = record("X",4)+record("Y",5)
    first,second = (filler,candidate*2) if h.startswith("late") else (candidate*2,filler)
    # Prior is read after both blocks. Measurements never feed their answers forward.
    distract = record("X",6)+record("Y",4)+record("Z",5)
    sham = "".join(row(z,"-") for z in "XYZ")
    parts = [intro,first,second,record(k,g)*4,BRIDGE,k+"=",sham,distract]
    assert all("|" not in part and "~" not in part for part in parts)
    return "|".join(parts).replace("\n","~")


def digest(x):
    return hashlib.sha256(x.encode()).hexdigest()


def panel_hash():
    bodies = {x:x for x in library()}
    return digest(Path(__file__).read_text()+HERMES+repr(MODELS)+repr(library())+
                  repr([(c,request(c,bodies)) for c in panel()]))
