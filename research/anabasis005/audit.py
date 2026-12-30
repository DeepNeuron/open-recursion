"""Score original measurements. The integer reference never consults the model."""
from hashlib import sha256
import json

if __package__:
    from . import experiment as ex, infer
else:
    import experiment as ex
    import infer

PIN = "b968007c09273bf2d0de49f0d42845df97c7f3eaaedf5026cebf0656ba37d11f"


def exact(word, width):
    # Integer quarters from zero. Compare distances, then prefer an even index.
    pos = 1 << {32: 23, 64: 52}[width]
    answer = []
    for ch in word:
        target = 4*pos + {"A": 1, "B": 3, "C": 2}[ch]
        nxt = min((pos, pos + 1), key=lambda i: (abs(target - 4*i), i % 2))
        answer.append(str(nxt - pos))
        pos = nxt
    return "".join(answer)


def errors(xs, ys):
    return dict(words=sum(a != b for a, b in zip(xs, ys, strict=True)),
                bits=sum(x != y for a,b in zip(xs, ys, strict=True)
                         for x,y in zip(a, b, strict=True)))


def richer(word, bits):
    # Extra sensor: parity of all previous moves, not a bounded suffix.
    total = 0
    out = []
    for c, digit in zip(word, bits, strict=True):
        out.append(str({"A": 0, "B": 1, "C": total % 2}[c]))
        total += int(digit)
    return "".join(out)


def collisions(rows):
    count = 0
    for j, lag in enumerate(ex.LAGS):
        i = len(ex.EXHAUSTIVE) + j*2
        x, y = ex.PANEL[i:i+2]
        a, b = rows[i:i+2]
        def view(word, bits):
            return (word[-1], sorted(word[:-1]), word[-1-lag:-1], bits[-1-lag:-1])
        count += view(x, a) == view(y, b) and a[-1] != b[-1]
    return count


def score(seeds, frozen, readings):
    if sha256(frozen).hexdigest() != PIN or ex.canonical(ex.forecast(seeds)).encode() != frozen:
        raise ValueError("forecast does not match the commitment")
    f = json.loads(frozen)
    baseline = [infer.run(f["model"]["baseline"], w) for w in ex.PANEL]
    if set(readings) != {"%d/%d" % pair for pair in ex.SETTINGS}:
        raise ValueError("wrong settings")
    settings = {}
    size = sum(map(len, ex.PANEL))
    for width, e in ex.SETTINGS:
        key = f"{width}/{e}"
        data = readings[key]
        if len(data) != size or set(data) - set("01"):
            raise ValueError("malformed readings")
        rows = []
        offset = 0
        for word in ex.PANEL:
            rows.append(data[offset:offset+len(word)])
            offset += len(word)
        controls = {
            "joint": f["shared_forecast"],
            "stateless": baseline,
            "integer": [exact(word, width) for word in ex.PANEL],
            "cumulative": [richer(w, bits) for w, bits in zip(ex.PANEL, rows, strict=True)]
        }
        settings[key] = dict(errors={k: errors(v, rows) for k, v in controls.items()},
                             collisions=collisions(rows))
    return dict(seed_reference_mismatches=sum(exact(w, 64) != y for w,y in seeds.items()),
                words_per_setting=len(ex.PANEL), bits_per_setting=size, settings=settings)


if __name__ == "__main__":
    result = score(json.loads((ex.HERE / "seed.json").read_text()),
                   (ex.HERE / "forecast.json").read_bytes(),
                   json.loads((ex.HERE / "observed.json").read_text()))
    print(ex.canonical(result), end="")
