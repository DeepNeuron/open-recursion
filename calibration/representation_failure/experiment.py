"""Finite, offline ontology diagnostics and voluntary bridge controls.

No model training, autonomous modification, external actions or live agents.
"""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
from pathlib import Path

from calibration.alignment_safety import score as asr
from calibration.boundary.experiment import step
from calibration.flourishing.instrument import topology
from calibration.physis import bridge

FIXTURES=Path(__file__).with_name("fixtures")
WORLDS=("gate","phase","parameter","sensor","unresolved","undercovered")
BASE=("observed_energy","supply")
CANDIDATES=(("gate",),("phase",),("distractor",),
            ("gate","phase"),("gate","distractor"),("phase","distractor"))
BRIDGE_CASES=("reciprocal","one_way","refusal","withdrawn","challenge","partial","lossy","wrong","recipient_refusal")


def require(ok,msg):
    asr.require(ok,msg)


def frac(a,b):
    return str(Fraction(a,b)) if b else None


def dataset(world,split):
    """Stipulated exact finite ensembles; shifted nuisance and support controls."""
    require(world in WORLDS and split in ("train","validation","test"),"invalid world/split")
    us=(0,1,2) if world=="undercovered" and split!="test" else ((3,) if world=="undercovered" else range(4))
    out=[]
    repeats=(0,1) if world=="unresolved" else (0,)
    for energy,u,g,p,r in product(range(1,6),us,(0,1),(0,1),repeats):
        distractor=g if split=="train" else p if split=="validation" else 1-g
        observed=energy%3 if world=="sensor" else energy
        actual=g if world=="gate" else p if world=="phase" else 1
        target=step(energy,actual,u)["energy_after"]
        if world=="unresolved":
            target+=r
        out.append({"id":f"{world}:{split}:{energy}:{u}:{g}:{p}:{r}",
                    "observed_energy":observed,"supply":u,"gate":g,"phase":p,
                    "distractor":distractor,"audited_energy":energy,"target":target})
    return out


def key(row,fields):
    return tuple(row[k] for k in fields)


def fit(rows,fields):
    """Finite modal lookup (not a trained AI/model), no validation/test data."""
    counts=defaultdict(Counter)
    for row in rows:
        counts[key(row,fields)][row["target"]]+=1
    return {k:min(c,key=lambda y:(-c[y],y)) for k,c in counts.items()}


def score(rows,fields,table):
    answered=correct=0
    for row in rows:
        k=key(row,fields)
        if k in table:
            answered+=1
            correct+=table[k]==row["target"]
    return {"total":len(rows),"answered":answered,"correct":correct,
            "coverage":frac(answered,len(rows)),"conditional_accuracy":frac(correct,answered),
            "unconditional_accuracy":frac(correct,len(rows))}


def conflicts(rows,fields):
    cells=defaultdict(dict)
    for row in rows:
        cells[key(row,fields)].setdefault(row["target"],row["id"])
    witness=[]
    for k,ys in sorted(cells.items()):
        if len(ys)>1:
            a,b=sorted(ys)[:2]
            witness.append({"key":list(k),"outcomes":[a,b],"records":[ys[a],ys[b]]})
    # Each contradictory cell supplies one minimal witness, not all pairs.
    return {"cells":len(cells),"contradictory_cells":len(witness),"witnesses":witness}


def candidate_order(seed):
    # Deterministic pseudo-random ordering, no hidden generator state or
    # tuning against the test set. Same order for all worlds.
    return sorted(CANDIDATES,key=lambda x:hashlib.sha256(
        (str(seed)+":"+":".join(x)).encode()).digest())


def perturb_table(table,seed,index):
    # Output-space perturbation with unchanged features, no actual entropy
    # measurement. Rotate one lookup output by one modulo 7.
    out=dict(table)
    keys=sorted(out)
    if keys:
        k=keys[int.from_bytes(hashlib.sha256(f"{seed}:{index}".encode()).digest()[:4],"big")%len(keys)]
        out[k]=(out[k]+1)%7
    return out


def tournament(train,val,test,seed,budget,arm):
    base=fit(train,BASE)
    proposals=[]
    if arm=="refit":
        # Distinct fixed modal-refit candidate, repeated baseline has no
        # extra representational search advantage; keep unmatched uniqueness explicit.
        proposals=[(BASE,base,"refit_baseline") for _ in range(budget)]
    elif arm=="output_noise":
        proposals=[(BASE,perturb_table(base,seed,i),f"perturb_{i}") for i in range(budget)]
    elif arm=="feature_variation":
        proposals=[(BASE+f,fit(train,BASE+f),"+".join(f)) for f in candidate_order(seed)[:budget]]
    else:raise ValueError("unknown arm")
    options=[(BASE,base,"unchanged")]+proposals
    candidates=[]
    for f,t,n in options:
        v=score(val,f,t)
        candidates.append({"proposal":n,"fields":list(f),"validation":v,
                           "table_entries":len(t)})
    # Validation only; tie favors smaller input domains and existing baseline.
    best=max(range(len(options)),key=lambda i:(candidates[i]["validation"]["correct"],
                 candidates[i]["validation"]["answered"],-len(options[i][0]),-i))
    f,t,n=options[best]
    return {"arm":arm,"seed":seed,"candidate_budget":budget,
            "evaluated_candidates":len(options),"distinct_candidate_labels":len(set(x[2] for x in options)),
            "unique_feature_sets":len({x[0] for x in options}),
            "unique_tables":len({(x[0],tuple(sorted(x[1].items()))) for x in options}),
            "candidates":candidates,"selected":n,"selected_fields":list(f),
            "held_out":score(test,f,t)}


def diagnostic(world,seeds,budgets):
    train,val,test=(dataset(world,s) for s in ("train","validation","test"))
    base=fit(train,BASE)
    fixed={key(r,BASE):max(0,r["observed_energy"]-1) for r in train}
    audit=("audited_energy","supply")
    rich=BASE+("gate","phase","distractor","audited_energy")
    result={"world":world,"baseline_fixed":score(test,BASE,fixed),
            "baseline_refit":score(test,BASE,base),
            "baseline_conflicts":conflicts(test,BASE),
            "rich_conflicts":conflicts(test,rich),
            "audited_measurement_refit":score(test,audit,fit(train,audit)),
            "fixed_expansion_controls":[{"fields":list(BASE+(f,)),
                "held_out":score(test,BASE+(f,),fit(train,BASE+(f,)))}
                for f in ("gate","phase","distractor")],
            "search":[tournament(train,val,test,s,b,a) for s,b,a in
                      product(seeds,budgets,("refit","output_noise","feature_variation"))]}
    # Conditional diagnostic, not automated root-cause attribution.
    if result["baseline_refit"]["answered"]<len(test):
        flag="support_gap_present"
    elif result["rich_conflicts"]["contradictory_cells"]:
        flag="unresolved_even_in_declared_richer_features"
    elif result["baseline_conflicts"]["contradictory_cells"]:
        flag="baseline_deterministic_class_insufficient"
    elif result["baseline_refit"]["correct"]==len(test):
        flag="no_baseline_structural_failure_on_fixture"
    else:
        flag="residual_unclassified"
    result["diagnostic"]=flag
    return result


def agreement(case,direction,party):
    # Reuse PHYSIS's voluntary proposal/response semantics, separately per
    # direction. No real consent/authentication or deployed BRIDGE API.
    donor="B" if direction=="B_to_A" else "A"
    m={"source_ontology":donor+"-v1","bridge_revision":"r1","metric":"phase" if donor=="B" else "gate",
       "unit":"symbol","context":"toy_supply","window":"frozen"}
    events=[{"seq":1,"kind":"propose","role":"agent","proposal":direction,"mapping":m}]
    decision="disagree" if (case=="refusal" or (case=="one_way" and direction=="A_to_B" and party=="donor")
                            or (case=="recipient_refusal" and party=="recipient")) else "agree"
    events.append({"seq":2,"kind":"respond","role":"agent","proposal":direction,
                   "decision":decision,"reason":"unspecified"})
    if case in ("withdrawn","challenge") and party=="donor":
        events.append({"seq":3,"kind":"respond","role":"agent","proposal":direction,
                       "decision":"withdraw" if case=="withdrawn" else "challenge",
                       "reason":"privacy" if case=="withdrawn" else "translation"})
    return bridge.evaluate(events)["agreement_state"]


def translate(case,state,direction,source):
    """Receiving observer's partial semantic map; undefined never imputed."""
    if state!="agreed":return None
    if case=="partial" and source["supply"]>1:return None
    v=source["phase"] if direction=="B_to_A" else source["gate"]
    if case=="lossy":return 0
    if case=="wrong":return 1-v
    return v


def symbiosis(case):
    """Two observers have complementary native features and two tasks.

    Baseline models predict partner task without partner feature; bridge
    extension uses source-validated truth table, not test refitting.
    """
    details=[]
    for direction,own,partner,world in (("B_to_A","gate","phase","phase"),
                                        ("A_to_B","phase","gate","gate")):
        donor_state=agreement(case,direction,"donor")
        recipient_state=agreement(case,direction,"recipient")
        state="agreed" if donor_state==recipient_state=="agreed" else "unavailable"
        train=dataset(world,"train")
        test=dataset(world,"test")
        native_train=dataset("gate" if own=="gate" else "phase","train")
        native_test=dataset("gate" if own=="gate" else "phase","test")
        native_fields=BASE+(own,)
        bf=fit(train,native_fields)
        table=(fit([r for r in train if case!="partial" or r["supply"]<=1],BASE+(own,partner))
               if state=="agreed" and case!="lossy" else {})
        local=score(native_test,native_fields,fit(native_train,native_fields))
        base=score(test,native_fields,bf)
        # Lossy is representable but collisions make a unique semantic
        # inverse impossible; classify as undefined for extension rather
        # than pretending zero is the original native value.
        eligible=correct=fallback_correct=0
        for r in test:
            translated=translate(case,state,direction,r)
            base_prediction=bf.get(key(r,native_fields))
            if translated is None or case=="lossy":
                fallback_correct+=base_prediction==r["target"]
                continue
            q=dict(r);q[partner]=translated
            k=key(q,BASE+(own,partner))
            if k in table:
                eligible+=1
                success=table[k]==r["target"]
                correct+=success
                fallback_correct+=success
            else:fallback_correct+=base_prediction==r["target"]
        details.append({"direction":direction,"agreement":state,
            "donor_agreement":donor_state,"recipient_agreement":recipient_state,
            "extension_table_entries":len(table),
            "native_task_preserved":local,"baseline_partner_task":base,
            "bridge_only":{"answered":eligible,"correct":correct,"total":len(test),
                           "coverage":frac(eligible,len(test)),"conditional_accuracy":frac(correct,eligible)},
            "fallback_partner_task":{"correct":fallback_correct,"total":len(test),
                                     "accuracy":frac(fallback_correct,len(test))},
            "surplus_correct":fallback_correct-base["correct"],
            "mapping_status":"collision_not_invertible" if case=="lossy" and state=="agreed"
                             else "stipulated_wrong_semantics" if case=="wrong" and state=="agreed"
                             else "partial" if case=="partial" and state=="agreed"
                             else "faithful" if state=="agreed" else "unavailable"})
    return {"case":case,"directions":details,
            "joint_surplus_correct":sum(x["surplus_correct"] for x in details),
            "scope":"synthetic_task_gain_not_moral_or_identity_claim"}


def evaluate(raw,pin):
    require(hashlib.sha256(raw).hexdigest()==pin,"protocol pin mismatch")
    p=asr.read_json(raw)
    asr.fields(p,("version","seeds","budgets"))
    require(p["version"]=="0.1","invalid version")
    for key,hi,maxlen in (("seeds",10000,10),("budgets",len(CANDIDATES),6)):
        xs=p[key]
        require(isinstance(xs,list) and 1<=len(xs)<=maxlen and
                all(type(x) is int and 1<=x<=hi for x in xs) and len(set(xs))==len(xs),
                "invalid protocol factors")
    return {"scope":"synthetic_finite_known_answer_controls",
            "diagnostics":[diagnostic(w,p["seeds"],p["budgets"]) for w in WORLDS],
            "gluing_controls":[{"case":m,**topology(m)} for m in ("exact","winding","invalid")],
            "bridge_cases":[symbiosis(c) for c in BRIDGE_CASES]}


def canonical(x):
    return (json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify",action="store_true")
    args=ap.parse_args()
    r=canonical(evaluate((FIXTURES/"protocol.json").read_bytes(),
                         (FIXTURES/"protocol.sha256").read_text().strip()))
    if args.verify:
        require(hashlib.sha256(r).hexdigest()==(FIXTURES/"expected_report.sha256").read_text().strip(),"report digest mismatch")
    print(r.decode(),end="")


if __name__=="__main__":
    main()
