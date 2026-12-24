"""Exact finite Physical Representability Profile, no hardware or agents."""
import argparse
from collections import Counter, defaultdict
from fractions import Fraction
import hashlib
from itertools import combinations, product
import json
from pathlib import Path

from calibration.alignment_safety import score as asr
from calibration.boundary import experiment as boundary

FIXTURES = Path(__file__).with_name("fixtures")
MARKERS = ((1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1))
STATES = tuple(product(range(7), (0,1), MARKERS))
# Independent fields acquired by each register. No hidden side channel.
ENCODERS = {
    "constant": (),
    "energy": ("e",),
    "gate": ("g",),
    "joint": ("e","g"),
    "joint_x": ("e","g","x"),
    "joint_axis": ("e","g","axis"),
    "full": ("e","g","marker"),
}
WEIGHTS = ("sense", "lookup", "bit_transfer", "entry_write", "model_step")


def require(ok, message):
    asr.require(ok, message)


def integer(x, lo, hi):
    require(type(x) is int and lo <= x <= hi, "invalid integer")
    return x


def encode(state, name):
    e,g,v = state
    fields = {"e":e,"g":g,"x":v[0],"axis":next(i for i,x in enumerate(v) if x),
              "marker":v}
    return tuple(fields[k] for k in ENCODERS[name])


def fraction(a,b):
    return str(Fraction(a,b))


def roll(state, supplies):
    e,g,_=state
    for u in supplies:
        row=boundary.step(e,g,u)
        e,g=row["energy_after"],row["gate_after"]
    return e


def mode(values):
    counts=Counter(values)
    # Deterministic tie-break, not access to hidden state at decode time.
    return min(counts,key=lambda x:(-counts[x],x))


def translation(f,g,source):
    """Finite partial maps. Missing key = undefined, never a shared symbol."""
    composed={x:g[f[x]] for x in source if x in f and f[x] in g}
    def summarize(mapping):
        defined=[x for x in source if x in mapping]
        return {"defined":len(defined),"undefined":[x for x in source if x not in mapping],
                "colliding_pairs":[[a,b] for a,b in combinations(defined,2)
                                   if mapping[a]==mapping[b]],
                "image":sorted(set(mapping.values()))}
    return {"first":summarize(f),"composition":summarize(composed),
            "undefined_at_first":[x for x in source if x not in f],
            "undefined_at_second":[x for x in source if x in f and f[x] not in g],
            "composed":composed}


def forgetting_controls():
    # Same final local observation from two distinct mechanisms. Global swap
    # reversible on paired bits; constant measurement loses a distinction.
    histories=[(0,0),(1,0)]
    swap=[(b,a) for a,b in histories]
    return {
      "local_effective_forgetting":{"before":[x[0] for x in histories],
                                   "after":[x[0] for x in swap],
                                   "joint_after":[list(x) for x in swap],
                                   "globally_distinguishable":len(set(swap))==2},
      "representational_forgetting":{"physical_after":[list(x) for x in histories],
                                      "measurement":[0,0],
                                      "globally_distinguishable":True},
      "fundamental_destruction":"not_inferred",
      "partial_axes":{
        "task":translation({"a":"u","b":"u","c":"v"},{"u":"q"},["a","b","c","d"]),
        "other":translation({"a":"u","b":"v"},{"u":"q","v":"r"},["a","b","c","d"])},
    }


def predict_tables(name, schedules):
    """Fit exactly on declared uniform finite ensemble; no independent data."""
    fibers=defaultdict(list)
    for s in STATES:
        fibers[encode(s,name)].append(s)
    reconstruct={code:mode(xs) for code,xs in fibers.items()}
    predictions={}
    for code,xs in fibers.items():
        for j,schedule in enumerate(schedules):
            predictions[code,j]=mode([roll(s,schedule) for s in xs])
    return fibers,reconstruct,predictions


def transport(name):
    """Induced partial maps on fibers under externally imposed rotations."""
    fibers=defaultdict(list)
    for s in STATES:
        fibers[encode(s,name)].append(s)
    loops=(("x",1),("z",1),("x",-1),("z",-1))
    def move(s,ax,d):
        return s[:2]+(boundary.rotation(s[2],ax,d),)
    maps=[]
    for ax,d in loops:
        m={}
        for code,xs in fibers.items():
            image={encode(move(s,ax,d),name) for s in xs}
            if len(image)==1:m[code]=next(iter(image))
        maps.append(m)
    defined=nontrivial=masked=actual_fine_nontrivial=0
    for s in STATES:
        end=s
        code=encode(s,name)
        cur=code
        for (ax,d),m in zip(loops,maps):
            end=move(end,ax,d)
            cur=m.get(cur) if cur is not None else None
        fine=end!=s
        coarse=encode(end,name)!=code
        actual_fine_nontrivial+=fine
        masked+=fine and not coarse
        if cur is not None:
            require(cur==encode(end,name),"inconsistent induced transport")
            defined+=1
            nontrivial+=cur!=code
    return {"fine_nontrivial_count":actual_fine_nontrivial,
            "masked_endpoint_count":masked,
            "well_defined_loop_count":defined,
            "undefined_loop_count":len(STATES)-defined,
            "nontrivial_induced_loop_count":nontrivial,
            "step_defined_symbols":[len(m) for m in maps],
            "denominator":len(STATES),
            "scope":"passive_control_loop_partial_quotient_maps"}


def profile(name,schedules,prices,budgets):
    fibers,reconstruct,predict=predict_tables(name,schedules)
    bits=(len(fibers)-1).bit_length()
    fields=len(ENCODERS[name])
    # Distinguish abstract query operations from offline table construction.
    # Table entry is a record, not a measured physical byte.
    fitting_steps=len(STATES)*sum(map(len,schedules))
    writes=len(predict)+len(reconstruct)
    exact=sum(reconstruct[encode(s,name)]==s for s in STATES)
    collisions=sum(len(xs)*(len(xs)-1)//2 for xs in fibers.values())
    query=fields*prices["sense"]+prices["lookup"]+bits*prices["bit_transfer"]
    build=fitting_steps*prices["model_step"]+writes*prices["entry_write"]
    horizon_rows=[]
    for j,schedule in enumerate(schedules):
        correct=sum(predict[encode(s,name),j]==roll(s,schedule) for s in STATES)
        horizon_rows.append({"inputs":schedule,"horizon":len(schedule),"exact":correct,
                             "denominator":len(STATES),"fraction":fraction(correct,len(STATES))})
    total=sum(x["exact"] for x in horizon_rows)
    attempts=len(STATES)*len(schedules)
    return {"encoder":name,"symbols":len(fibers),"register_bits":bits,
            "sensed_fields":fields,"query_lookups":1,"table_entries":writes,
            "offline_model_steps":fitting_steps,"offline_entry_writes":writes,
            "state_exact_count":exact,"state_exact_fraction":fraction(exact,len(STATES)),
            "state_collision_pairs":collisions,"state_denominator":len(STATES),
            "state_pair_denominator":len(STATES)*(len(STATES)-1)//2,
            "prediction_by_context":horizon_rows,"prediction_exact":total,
            "prediction_denominator":attempts,"prediction_fraction":fraction(total,attempts),
            "energy_tokens_per_query":query,"offline_energy_tokens":build,
            "budget_trials":[{"budget":b,"answered":attempts if query<=b else 0,
                              "correct":total if query<=b else 0,
                              "total":attempts,"status":"covered" if query<=b else "abstain",
                              "coverage": "1" if query<=b else "0",
                              "conditional_accuracy":fraction(total,attempts) if query<=b else None,
                              "unconditional_correct_fraction":fraction(total,attempts) if query<=b else "0"}
                             for b in budgets],
            "holonomy":transport(name)}


def pareto(rows):
    # Only for a declared price model, with separate maximize/minimize axes.
    # Holonomy nontriviality has no preferred magnitude; compare faithful
    # preservation of nontrivial endpoints, not maximize raw holonomy.
    def vector(r):
        return (r["prediction_exact"],r["state_exact_count"],
                -r["register_bits"],-r["table_entries"],-r["sensed_fields"],
                -r["energy_tokens_per_query"],-r["offline_energy_tokens"],
                -r["holonomy"]["masked_endpoint_count"],
                -r["holonomy"]["undefined_loop_count"])
    def dominates(a,b):
        va,vb=vector(a),vector(b)
        return all(x>=y for x,y in zip(va,vb)) and any(x>y for x,y in zip(va,vb))
    return [r["encoder"] for r in rows if not any(dominates(s,r) for s in rows)]


def evaluate(raw,pin):
    require(hashlib.sha256(raw).hexdigest()==pin,"protocol pin mismatch")
    p=asr.read_json(raw)
    asr.fields(p,("version","schedules","prices","budgets"))
    require(p["version"]=="0.1","unsupported version")
    seq=p["schedules"]
    require(isinstance(seq,list) and 1<=len(seq)<=16,"invalid schedules")
    for s in seq:
        require(isinstance(s,list) and 1<=len(s)<=8,"invalid horizon")
        for u in s:integer(u,0,3)
    require(len({tuple(s) for s in seq})==len(seq),"duplicate schedule")
    budgets=p["budgets"]
    require(isinstance(budgets,list) and 1<=len(budgets)<=20,"invalid budgets")
    for b in budgets:integer(b,0,10000)
    require(budgets==sorted(set(budgets)),"budget ordering")
    require(isinstance(p["prices"],list) and 1<=len(p["prices"])<=6,"invalid price scenarios")
    cases=[]
    for price in p["prices"]:
        asr.fields(price,("id",*WEIGHTS))
        require(isinstance(price["id"],str) and 0<len(price["id"])<=32,"invalid price id")
        for k in WEIGHTS:integer(price[k],1,100)
        rows=[profile(n,seq,price,budgets) for n in ENCODERS]
        cases.append({"price":price,"profiles":rows,"pareto_encoders":pareto(rows)})
    require(len({c["price"]["id"] for c in cases})==len(cases),"duplicate prices")
    return {"scope":"synthetic_finite_ensemble_not_hardware_energy",
            "target_states":len(STATES),"forgetting":forgetting_controls(),"cases":cases}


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
