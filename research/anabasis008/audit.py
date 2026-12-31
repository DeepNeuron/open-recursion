"""Recompute the exact pre-transfer commitments before scoring."""
from collections import Counter
from hashlib import sha256
import json

if __package__:
    from . import experiment as ex, forecast, infer
else:
    import experiment as ex
    import forecast
    import infer

PINS = {
    "seed": "4d3ed59d13e530988491c6b7b216486e3580f982d97d9e501e19c59863592f80",
    "forecast": "969da86e54cd15a8cf0a961371bd99f2a2a9a03776f4c1f58a99f545613e16fc",
    "observed": "945f7ecd09c95962ad788efe926cb411410b415bf22073a6e8884d862a2fac1d",
}


def pinned(key):
    raw = (ex.HERE/(key+".json")).read_bytes()
    if sha256(raw).hexdigest() != PINS[key]:
        raise ValueError("changed "+key)
    return json.loads(raw)


def first_zero(s):
    return s.find("0")+1 or None


def errors(predicted, actual):
    pairs = list(zip(predicted, actual, strict=True))
    return dict(traces=sum(x!=y for x,y in pairs),
                bits=sum(a!=b for x,y in pairs for a,b in zip(x,y,strict=True)),
                first_zero=sum(first_zero(x)!=first_zero(y) for x,y in pairs))


def absolute(word, x, y):
    # Independent oracle with complete access to the physical setup.
    # The i-th request for each component succeeds iff i <= initial distance.
    nx = ny = 0
    for cmd in word:
        nx += cmd in "AB"
        ny += cmd in "BC"
        yield str(int((cmd in "AB" and nx <= x) or (cmd in "BC" and ny <= y)))


def score(seed, plan, actual):
    if ex.canonical(forecast.freeze(seed)) != ex.canonical(plan):
        raise ValueError("forecast changed")
    schedule = ex.schedule()
    for (_,_,_,_,w), bits in zip(schedule,actual,strict=True):
        if set(bits)-set("01") or len(bits)!=len(w):
            raise ValueError("malformed observations")
    predictions = {law:list(forecast.streams(seed,plan["selected"],law)) for law in forecast.LAWS}
    if {law:forecast.commitment(v) for law,v in predictions.items()} != plan["streams"]:
        raise ValueError("stream mismatch")
    predictions["absolute"] = ["".join(absolute(w,x,y)) for _,_,x,y,w in schedule]
    per_setting = {}
    for width, e in ex.SETTINGS:
        idx = [i for i,r in enumerate(schedule) if r[:2] == (width,e)]
        rows = [actual[i] for i in idx]
        common = [actual[i] for i in idx if schedule[i][-1] == "ABCACB"*100]
        # Tight lower bounds even for a masked observer given hindsight.
        masked = dict(distinct=len(set(common)),
                      trace_errors=len(common)-max(Counter(common).values()),
                      bit_errors=sum(min(col.count("0"),col.count("1"))
                                     for col in zip(*common,strict=True)))
        per_setting[f"{width}/{e}"] = dict(
            errors={law:errors([p[i] for i in idx],rows) for law,p in predictions.items()},
            first_zero=[first_zero(w) for w in rows],
            recovered_traces=sum("01" in w for w in rows),
            zeros_before_move=sum(w[:w.rfind("1")].count("0") for w in rows if "1" in w),
            masked_common_word=masked)
    # A private minimum is a complete law for its two observed commands.
    # Challenge each with the shared pure B transfer word (supplementary).
    private = {}
    for side in ("left","right"):
        result = plan["models"][side]
        choice, = result["minimum"]
        channels = [c for c in result["channels"] if c["coeff"] in choice]
        private[side] = sum("".join(infer.predict(channels,
            seed["initial"][ex.STARTS.index((x,y))], iter(w))) != bits
            for (_,_,x,y,w),bits in zip(schedule,actual,strict=True) if set(w)=={"B"})
    return dict(calibration_misses=sum(row[-1]!=1 for row in seed["left"]+seed["right"]),
                traces=len(actual), bits=sum(map(len,actual)), settings=per_setting,
                errors={law:errors(pred,actual) for law,pred in predictions.items()},
                private_B_wrong_traces=private)


if __name__ == "__main__":
    print(ex.canonical(score(*(pinned(name) for name in PINS))),end="")
