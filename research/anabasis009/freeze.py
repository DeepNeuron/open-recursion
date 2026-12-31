"""Run both searches, recording the full minimum families before transfer."""
import json
from functools import partial

if __package__:
    from . import graphs, trial
else:
    import graphs, trial


def search():
    judges = {name: partial(trial.accept, world=name)
              for name in ("chain", "grid", "twin", "zip")}
    a, b = (graphs.solve(f, judges) for f in (graphs.grow, graphs.tables))
    if a != b:
        raise ValueError("enumerations disagree", a, b)
    return a


if __name__ == "__main__":
    print(json.dumps(search(), sort_keys=True, indent=2))
