"""Collect only fixed three-digit logit vectors. No history is written to a live agent."""
import csv
from hashlib import file_digest
from itertools import groupby
from pathlib import Path
import subprocess
import sys

from ..collect import WEIGHTS
from . import protocol as p, dispatch


def collect(binary,weights,checkout,path):
    bodies=dispatch.load(checkout)
    with path.open("x",newline="") as f:
        out=csv.writer(f,lineterminator="\n")
        out.writerow(p.HEADER)
        for model,cases in groupby(p.panel(),lambda c:p.MODELS[c[0]]):
            weight=weights/(model+".gguf")
            with weight.open("rb") as w:
                if file_digest(w,"sha256").hexdigest()!=WEIGHTS[model]:
                    raise ValueError("weight")
            with subprocess.Popen([str(binary.resolve()),str(weight)],text=True,
                                  stdin=subprocess.PIPE,stdout=subprocess.PIPE) as proc:
                try:
                    for i,c in enumerate(cases,1):
                        msg=p.request(c,bodies)
                        print(msg,file=proc.stdin,flush=True)
                        z=list(map(int,proc.stdout.readline().split()))
                        if len(z)!=35:
                            raise ValueError("probe")
                        out.writerow([*c,p.digest(msg),*z])
                        if i%20==0:
                            f.flush()
                            print(model,i,flush=True)
                    proc.stdin.close()
                    if proc.wait(timeout=30)!=0:
                        raise ValueError("process")
                finally:
                    if proc.poll() is None:
                        proc.terminate()


if __name__=="__main__":
    collect(*map(Path,sys.argv[1:]))
