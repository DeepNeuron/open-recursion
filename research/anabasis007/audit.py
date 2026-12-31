"""Replay compressed first observations and challenge the certificate."""
from hashlib import sha256
from itertools import product
import json

if __package__:
    from . import experiment as ex
    from .warning import warning
else:
    import experiment as ex
    from warning import warning

PINS = {
    "forecast": "89b8d3d13fbc3a76452868b3f7d94a9ac7b1964473f0a5041c10ad0449a1b7a3",
    "prefix": "7d436b787fbe2f27a32de60a584b12ebcd2297046df38c98ff00a967c3aa5228",
    "continuation": "d74af9c8c25fe4945734193e750d635ba9ce04724669be0ebad47a84d2eef9ec",
}


def pinned(name):
    data = (ex.HERE / (name + ".json")).read_bytes()
    if sha256(data).hexdigest() != PINS[name]:
        raise ValueError("changed " + name)
    return json.loads(data)


def decode(row, length):
    runs = row["runs"]
    if (not runs or any(type(n) is not int or n < 0 for n in runs)
            or 0 in runs[1:] or sum(runs) != length):
        raise ValueError("bad run lengths")
    s = "".join("10"[j % 2]*n for j, n in enumerate(runs))
    if sha256(s.encode()).hexdigest() != row["sha256"]:
        raise ValueError("bit digest mismatch")
    return s


def integer_first(width, gap):
    # Units are quarters of the initial spacing. Jump across the uniform
    # region, then check the new grid using integer distances, ties to even.
    edge = 4 << {32: 24, 64: 53}[width]
    start = edge - 4*gap

    def delta(pos):
        stride = 4 if pos < edge else 8
        lo, rem = divmod(pos+3, stride)
        nearest = lo + int(2*rem > stride or (2*rem == stride and lo % 2))
        return nearest*stride-pos

    count, residual = divmod(edge-start, delta(start))
    if residual or delta(edge) != 0:
        raise ValueError("integer grid not stationary at edge")
    return count+1


def census(k):
    """Exhaust all unary tables on k labelled states, fixed reset zero."""
    stalls = [0]*k
    forever = 0
    for dest in product(range(k), repeat=k):
        for output in product((0, 1), repeat=k):
            s = 0
            seen = set()
            while output[s] and s not in seen:
                seen.add(s)
                s = dest[s]
            if s in seen:
                forever += 1
            else:
                stalls[len(seen)] += 1
    return dict(first_stall_counts=stalls, all_moves=forever)


def controls():
    # Finite states alone permit cycling. Unbounded progress permits counting.
    toggle = [i % 2 for i in range(17)]
    counter = list(range(17))
    capped = [min(i, 4) for i in counter]
    def bits(xs):
        return "".join(str(int(x != y)) for x, y in zip(xs, xs[1:]))
    return {name: dict(trace=bits(xs), alarm=warning(bits(xs), ex.K, contract))
            for name, xs, contract in [
                ("unbounded", counter, False), ("toggle", toggle, False),
                ("small_cap", capped, True), ("false_contract", toggle, True)]}


def score(plan, prefixes, full):
    if plan != ex.forecast():
        raise ValueError("plan changed")
    records = []
    for case, f, p, r in zip(ex.CASES, plan, prefixes, full, strict=True):
        width, _, gap = case
        if p["case"] != list(case) or r["case"] != list(case):
            raise ValueError("wrong setting")
        bits = decode(r, gap+8)
        if ex.readout(case, bits[:ex.K], "prefix") != p:
            raise ValueError("prefix replay mismatch")
        first = bits.find("0")+1 or None
        target = "1"*f["runs"][0] + "0"*f["runs"][1]
        errors = 0 if target == bits else sum(x != y for x, y in zip(target, bits, strict=True))
        records.append(dict(case=list(case), alarm=p["alarm"], blind=p["blind"],
                            first_zero=first, integer_first=integer_first(width, gap),
                            further_moves=(first-1-p["alarm"] if first and p["alarm"] else None),
                            forecast_errors=errors, all_move_errors=bits.count("0")))
    return dict(settings=records, census=[census(k) for k in range(1,5)], controls=controls())


if __name__ == "__main__":
    print(ex.canonical(score(*(pinned(name) for name in PINS))), end="")
