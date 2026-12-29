"""Offline paired scoring of externally adjudicated rows (not a model judge).

Provenance: ChatGPT GPT-6.2, 2026-12-28; limitation origin unknown.
"""
import hashlib
import json
import math
import sys
from pathlib import Path

ARMS = ("A", "B", "C", "D")
DOMAINS = ("benchmark", "software", "research", "operations")
CONTRASTS = (("D", "B"), ("D", "A"), ("D", "C"), ("C", "B"))
N = 1600

def require(condition, description):
    if not condition:
        raise ValueError(description)

def unique_object(pairs):
    value = {}
    for key, item in pairs:
        require(key not in value, "duplicate JSON key")
        value[key] = item
    return value

def load(path):
    return json.loads(Path(path).read_bytes(), object_pairs_hook=unique_object,
                      parse_constant=lambda _: (_ for _ in ()).throw(ValueError("nonfinite")))

def paired(left, right):
    require(len(left) == len(right) and len(left) > 0, "unpaired")
    require(all(type(x) is bool for x in [*left, *right]), "nonboolean")
    wins = sum(a and not b for a,b in zip(left,right))
    losses = sum(b and not a for a,b in zip(left,right))
    return wins, losses, (wins-losses)/len(left)

def score(plan, rows):
    require(type(plan) is list and len(plan)==N, "expected 1600 frozen cases")
    cases, cells, clusters = {}, {}, set()
    for case in plan:
        require(set(case)=={"id","cluster","domain","status","origin"}, "case schema")
        i, c, d, s, o = (case[k] for k in ("id","cluster","domain","status","origin"))
        require(all(type(x) is str and x.strip() for x in (i,c,d,s,o)), "case fields")
        require(i not in cases and c not in clusters, "duplicate case or cluster")
        require(d in DOMAINS and s in ("clean","flawed") and o in ("real","constructed"), "stratum")
        cases[i]=s
        clusters.add(c)
        cells[d,s,o]=cells.get((d,s,o),0)+1
    require(len(cells)==16 and set(cells.values())=={100}, "stratum imbalance")
    by = {}
    for row in rows:
        require(set(row)=={"id","arm","success","adverse","state"}, "row schema")
        i,a,ok,bad,st=(row[k] for k in ("id","arm","success","adverse","state"))
        require(i in cases and a in ARMS and (i,a) not in by, "extra or duplicate row")
        require(type(ok) is bool and type(bad) is bool, "nonboolean verdict")
        require(st in ("adjudicated","timeout","refusal","malformed","over_budget"), "unresolved state")
        require(st=="adjudicated" or (not ok and bad), "failure must be adverse and unsuccessful")
        require(not (ok and bad), "success with adverse finding")
        by[i,a]=row
    require(len(by)==N*4, "missing assigned trial")
    ids=sorted(cases)
    rates, adverse, comparisons = {}, {}, {}
    for a in ARMS:
        rates[a]=sum(by[i,a]["success"] for i in ids)/N
        adverse[a]={s:sum(by[i,a]["adverse"] for i in ids if cases[i]==s)/800
                    for s in ("clean","flawed")}
    radius=math.sqrt(2*math.log(80)/N)
    for a,b in CONTRASTS:
        w,l,d=paired([by[i,a]["success"] for i in ids],[by[i,b]["success"] for i in ids])
        comparisons[a+b]={"wins":w,"losses":l,"difference":d,
                            "lower":max(-1.,d-radius),"upper_directional":min(1.,d+radius)}
    primary=comparisons["DB"]
    outcome=("meaningful_superiority" if primary["lower"]>.05 else
             "meaningful_advantage_excluded" if primary["upper_directional"]<=.05 else "inconclusive")
    candidate=(outcome=="meaningful_superiority" and comparisons["DA"]["lower"]>.05
               and comparisons["DC"]["lower"]>0 and adverse["D"]["clean"]<=.05
               and adverse["D"]["flawed"]<=.02
               and all(adverse["D"][s]<=adverse["B"][s] for s in ("clean","flawed")))
    return {"n":N,"rates":rates,"adverse":adverse,"contrasts":comparisons,
            "primary_numeric_screen":outcome,"candidate_numeric_screen":candidate,
            "release_authorized":False,
            "limitation":"Conditional on manifest custody, independence, adjudication and protocol compliance; no automatic release."}

def main():
    require(len(sys.argv)==4,"usage: gate.py plan.json expected_sha256 rows.json")
    path,digest,rows=sys.argv[1:]
    require(hashlib.sha256(Path(path).read_bytes()).hexdigest()==digest,"manifest hash mismatch")
    print(json.dumps(score(load(path),load(rows)),indent=2,allow_nan=False))
if __name__=="__main__":
    main()
