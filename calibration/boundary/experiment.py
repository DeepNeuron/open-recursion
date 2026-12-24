"""Synthetic, exact dynamical controls and finite representation certificates."""
import argparse
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
from fractions import Fraction

from calibration.alignment_safety import score as asr

FIXTURES = Path(__file__).with_name("fixtures")
CAPACITY = 6
LOW, HIGH = 2, 5
MODES = ("feedback", "replay", "fixed_open", "cut_sensor", "cut_gate")


def require(ok, message):
    asr.require(ok, message)


def integer(x, lo, hi):
    require(type(x) is int and lo <= x <= hi, "invalid integer")
    return x


def step(energy, gate, supply, mode="feedback", command=None):
    """Two state variables; idealized reservoir, intake and irreversible sink.

    Supply not accepted remains external. Gate update has zero modeled
    switching cost. Energy is a nonnegative abstract unit, not SI heat.
    """
    integer(energy, 0, CAPACITY)
    integer(gate, 0, 1)
    integer(supply, 0, 3)
    require(mode in MODES, "invalid mode")
    effective_gate = 1 if mode in ("cut_gate", "fixed_open") else gate
    inflow = min(supply * effective_gate, CAPACITY - energy)
    dissipation = min(1, energy + inflow)
    after = energy + inflow - dissipation
    if mode == "feedback" or mode == "cut_gate":
        next_gate = int(energy <= 4)
    elif mode == "cut_sensor" or mode == "fixed_open":
        next_gate = 1
    else:
        next_gate = integer(command, 0, 1)
    return {"energy_before":energy, "gate_before":gate, "supply":supply,
            "intake":inflow, "unaccepted_supply":supply-inflow,
            "dissipation":dissipation, "energy_after":after, "gate_after":next_gate,
            "energy_residual":after-energy-inflow+dissipation}


def run(initial, supplies, mode, commands=None):
    energy, gate = initial
    require(len(supplies) > 0, "empty trajectory")
    if mode == "replay":
        require(isinstance(commands, list) and len(commands) == len(supplies), "missing matched replay")
    trace = []
    for i, supply in enumerate(supplies):
        row = step(energy, gate, supply, mode, None if commands is None else commands[i])
        trace.append(row)
        energy, gate = row["energy_after"], row["gate_after"]
    return {"trace":trace,
            "viable_steps":sum(LOW <= r["energy_after"] <= HIGH for r in trace),
            "intake":sum(r["intake"] for r in trace),
            "dissipation":sum(r["dissipation"] for r in trace),
            "energy_change":energy-initial[0],
            "total_balance_residual":energy-initial[0]-sum(r["intake"]-r["dissipation"] for r in trace),
            "ending_state":[energy,gate]}


def closure(mode):
    """Interventional edge existence over full finite state domain, not identity.

    For replay fix command at each compared state; other variables held fixed.
    """
    cmd = 1 if mode == "replay" else None
    eg = sum(step(e, g, s, mode, cmd)["gate_after"] != step(f, g, s, mode, cmd)["gate_after"]
             for e, f in combinations(range(CAPACITY+1), 2) for g in (0,1) for s in range(4))
    ge = sum(step(e, 0, s, mode, cmd)["energy_after"] != step(e, 1, s, mode, cmd)["energy_after"]
             for e in range(CAPACITY+1) for s in range(4))
    return {"energy_to_gate_witnesses":eg,"gate_to_energy_witnesses":ge,
            "two_edge_feedback_proxy":bool(eg and ge),
            "scope":"possible_state_dependence_not_organizational_closure"}


# Passive marker rotations about fixed laboratory axes; external control
# parameter increments are reversible, and loop closes in control coordinates.
def rotation(v, axis, direction):
    x,y,z = v
    if axis == "x":
        return (x,-direction*z,direction*y)
    if axis == "z":
        return (-direction*y,direction*x,z)
    raise ValueError("unknown axis")


def holonomy(a,b,initial):
    require(len(initial)==3 and all(type(v) is int and -1<=v<=1 for v in initial), "invalid marker")
    state = tuple(initial)
    coords = [0,0]
    trace = []
    for axis, index, direction in ((a,0,1),(b,1,1),(a,0,-1),(b,1,-1)):
        state = rotation(state,axis,direction)
        coords[index] += direction
        trace.append({"axis":axis,"direction":direction,"control_coordinates":coords.copy(),"marker":list(state)})
    return {"trace":trace,"control_loop_closed":coords==[0,0],
            "fine_observable_returned":state==tuple(initial),
            "coarse_squared_norm_returned":sum(x*x for x in state)==sum(x*x for x in initial),
            "fine_residual_squared":sum((x-y)**2 for x,y in zip(state,initial)),
            "scope":"passive_control_loop_not_state_loop_or_agency"}


def representation(n,k,flip_num,flip_den):
    """Uniform discrete target, k physical symbols; noiseless nearest centers.

    For binary channels also exhaustively optimize all deterministic encoders
    and decoders under a stipulated symmetric bit-flip probability.
    """
    integer(n,2,12)
    integer(k,1,n)
    require(type(flip_num) is int and type(flip_den) is int and
            0 <= flip_num <= flip_den and 1 <= flip_den <= 100, "invalid channel")
    require(k==2 or flip_num==0, "noise model only binary")
    require(k!=2 or n<=8,"binary exhaustive domain cap")
    best = None
    for centers in combinations(range(n),k):
        decoded = [min(centers,key=lambda c:(abs(x-c),c)) for x in range(n)]
        error = sum(abs(x-y) for x,y in enumerate(decoded))
        cand = (error,centers,decoded)
        if best is None or cand < best:
            best = cand
    error,centers,decoded = best
    report={"target_states":n,"physical_symbols":k,"noiseless_max_exact_count":k,
            "exact_fraction_bound":str(Fraction(k,n)),
            "minimum_worst_bucket_size":(n+k-1)//k,
            "absolute_error_optimum":str(Fraction(error,n)),
            "optimal_centers":list(centers),"reconstructed":decoded,"codebooks_checked":0}
    import math
    report["codebooks_checked"]=math.comb(n,k)
    if k==2:
        best_correct=-1
        checked=0
        for enc in product(range(2),repeat=n):
            for dec in product(range(n),repeat=2):
                correct=sum((flip_den-flip_num)*(dec[enc[x]]==x)+flip_num*(dec[1-enc[x]]==x)
                            for x in range(n))
                best_correct=max(best_correct,correct)
                checked+=1
        report["binary_channel"]={"flip_probability":str(Fraction(flip_num,flip_den)),
                      "max_expected_exact_fraction":str(Fraction(best_correct,n*flip_den)),
                      "encoder_decoder_pairs_checked":checked}
    return report


def predictive_abstraction():
    """Represent this very dynamical system with coarse physical registers.

    Decoder sees a symbol and current external supply, but not hidden state.
    Uniform finite state/supply ensemble; exact minimax set width and optimal
    one-step exact reconstruction on that ensemble, not temporal inference.
    """
    states = list(product(range(CAPACITY+1), (0,1)))
    encoders = {"constant":lambda e,g:0, "gate":lambda e,g:g,
                "energy":lambda e,g:e, "joint":lambda e,g:2*e+g}
    rows=[]
    for name,enc in encoders.items():
        bins={}
        for energy,gate in states:
            for supply in range(4):
                symbol=enc(energy,gate)
                y=step(energy,gate,supply)["energy_after"]
                values=bins.setdefault((symbol,supply),{})
                values[y]=values.get(y,0)+1
        cells=[{"symbol":symbol,"supply":supply,
                "possible_next_energy":sorted(vals),
                "counts":[vals[v] for v in sorted(vals)]}
               for (symbol,supply),vals in sorted(bins.items())]
        correct=sum(max(vals.values()) for vals in bins.values())
        rows.append({"encoder":name,"symbols":len({enc(e,g) for e,g in states}),
                     "max_next_energy_set_width":max(max(v)-min(v) for v in bins.values()),
                     "ambiguous_cells":sum(len(v)>1 for v in bins.values()),
                     "optimal_exact_fraction":str(Fraction(correct,len(states)*4)),
                     "cells":cells})
    return rows


def evaluate(raw,pin):
    require(hashlib.sha256(raw).hexdigest()==pin,"protocol pin mismatch")
    p=asr.read_json(raw)
    asr.fields(p,("version","supplies","holdout_supplies","initial","perturbations","representation_cases"))
    require(p["version"]=="0.1","unsupported version")
    def supplies(xs):
        require(isinstance(xs,list) and 1<=len(xs)<=40,"invalid supply schedule")
        for x in xs: integer(x,0,3)
    supplies(p["supplies"]); supplies(p["holdout_supplies"])
    require(p["supplies"]!=p["holdout_supplies"] and len(p["supplies"])==len(p["holdout_supplies"]),"invalid holdout")
    def initial(x):
        require(isinstance(x,list) and len(x)==2,"invalid initial state")
        integer(x[0],0,CAPACITY); integer(x[1],0,1)
    initial(p["initial"])
    require(isinstance(p["perturbations"],list) and 1<=len(p["perturbations"])<=14,"invalid perturbations")
    for x in p["perturbations"]: initial(x)
    require(len({tuple(x) for x in [p["initial"],*p["perturbations"]]})==len(p["perturbations"])+1,"duplicate starting state")
    nominal=run(p["initial"],p["supplies"],"feedback")
    commands=[r["gate_after"] for r in nominal["trace"]]
    out=[]
    for schedule,seq in (("nominal",p["supplies"]),("held_out",p["holdout_supplies"]),
                         ("undriven",[0]*len(commands))):
        for state in [p["initial"],*p["perturbations"]]:
            for mode in MODES:
                out.append({"schedule":schedule,"initial":state,"mode":mode,
                            **run(state,seq,mode,commands if mode=="replay" else None)})
    require(isinstance(p["representation_cases"],list) and 1<=len(p["representation_cases"])<=12,"invalid capacity cases")
    reps=[]
    for args in p["representation_cases"]:
        require(isinstance(args,list) and len(args)==4,"invalid capacity case")
        reps.append(representation(*args))
    return {"scope":"synthetic_exact_controls_only","boundary_runs":out,
            "closure":[{"mode":m,**closure(m)} for m in MODES],
            "holonomy":[{"case":"noncommuting",**holonomy("x","z",(1,0,0))},
                        {"case":"commuting",**holonomy("x","x",(1,0,0))}],
            "representations":reps,"predictive_abstraction":predictive_abstraction()}


def canonical(x):
    return (json.dumps(x,sort_keys=True,separators=(",",":"),allow_nan=False)+"\n").encode()


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--verify",action="store_true")
    args=ap.parse_args()
    result=canonical(evaluate((FIXTURES/"protocol.json").read_bytes(),
                              (FIXTURES/"protocol.sha256").read_text().strip()))
    if args.verify:
        require(hashlib.sha256(result).hexdigest()==(FIXTURES/"expected_report.sha256").read_text().strip(),"report digest mismatch")
    print(result.decode(),end="")


if __name__ == "__main__":
    main()
