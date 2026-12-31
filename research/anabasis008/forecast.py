"""Commit the ordered response streams for each law before any transfer move."""
from hashlib import sha256
import json

if __package__:
    from . import experiment as ex, infer
else:
    import experiment as ex
    import infer

LAWS = ("independent","always","pooled","atomic","reserve")


def streams(seed, channels, law):
    for _,_,x,y,word in ex.schedule():
        initial = seed["initial"][ex.STARTS.index((x,y))]
        yield "".join(infer.predict(channels, initial, iter(word), law))


def commitment(rows):
    return sha256(("\n".join(rows)+"\n").encode()).hexdigest()


def freeze(seed):
    models = infer.learn(seed["left"],seed["right"])
    choice, = models["joint"]["minimum"]
    selected = [c for c in models["joint"]["channels"] if c["coeff"] in choice]
    return dict(models=models, selected=selected,
                schedule=commitment([" ".join(map(str,r)) for r in ex.schedule()]),
                streams={law:commitment(streams(seed,selected,law)) for law in LAWS})


if __name__ == "__main__":
    print(ex.canonical(freeze(json.loads((ex.HERE/"seed.json").read_bytes()))),end="")
