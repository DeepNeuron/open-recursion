"""Run the preregistered menus. All target cases share the same frozen rule."""
import json
from itertools import permutations, product

from transfer import calibrate, candidates, selectors


def classroom():
    # Transcribed observation from the public 005 example. Its later review
    # is withheld during reconstruction of the admissible worlds.
    guesses, replies = "0000", "111010"
    questions, draft = [], ""
    for bit, r in zip(guesses, replies):
        questions.append(draft+bit)
        draft += bit if r == "1" else str(1-int(bit))
    questions += [draft, draft]
    worlds = ["".join(w) for w in product("01", repeat=4)]
    return [w for w in worlds if sum(w.startswith(q) != (r == "1")
            for q, r in zip(questions, replies, strict=True)) <= 2]


def source():
    worlds = classroom()
    actions = tuple(int(w[3]) for w in worlds)
    instruments = [calibrate(actions, readings) for readings in ("0012", "0102")]
    chosen = max(instruments, key=lambda p: p.split)
    log = []
    for p in instruments:
        log.append(dict(readings="".join(p.readings), chosen=p == chosen,
                        predictions=p.predictions, histogram=p.histogram,
                        mistakes=[w for w, a, b in zip(worlds, actions, p.predictions)
                                  if a != b]))
    history = [(p, bool(row["mistakes"])) for p, row in zip(instruments, log)]
    record = dict(words=worlds, actions=actions, trials=log,
                  masks=candidates(history), extended_masks=candidates(history, True),
                  failure_alone=candidates(history[:1]), success_alone=candidates(history[1:]))
    return history, record


def partitions(n, prefix=(0,)):
    if len(prefix) == n:
        yield prefix
    else:
        for value in range(max(prefix)+2):
            yield from partitions(n, prefix+(value,))


def errors(actions, predictions):
    return sum(1 << i for i, (a, b) in enumerate(zip(actions, predictions)) if a != b)


def panel(history, actions):
    probes = [calibrate(actions, p) for p in partitions(len(actions))]
    ranks = {name: [policy(p) for p in probes]
             for name, policy in selectors(history, actions).items()}
    stable = [errors(actions, p.predictions) for p in probes]
    shifted = [errors(actions, (p.predictions[-1], *p.predictions[1:-1], p.predictions[0]))
               for p in probes]
    counts = {key: {name: dict(errors=0, prevented=0, introduced=0) for name in ranks}
              for key in ("stable", "shift")}
    neither = changed = changed_neither = 0
    for i, j in permutations(range(len(probes)), 2):
        choice = {name: j if v[j] > v[i] else i for name, v in ranks.items()}
        alt = choice["history"] != choice["none"]
        changed += alt
        if stable[i] and stable[j]:
            neither += 1
            changed_neither += alt
        for kind, masks in (("stable", stable), ("shift", shifted)):
            baseline = masks[choice["none"]]
            for name, winner in choice.items():
                actual = masks[winner]
                score = counts[kind][name]
                score["errors"] += actual.bit_count()
                score["prevented"] += (baseline & ~actual).bit_count()
                score["introduced"] += (actual & ~baseline).bit_count()
    menus = len(probes)*(len(probes)-1)
    return dict(actions=actions, probes=len(probes), menus=menus, trials=menus*len(actions),
                changed=changed, neither=neither, changed_neither=changed_neither, **counts)


def measure():
    history, record = source()
    domains = dict(telescope=tuple(int(11 % period == 0) for period in (2, 3, 5, 7, 11)),
                   cargo=tuple(int(w > 3)+int(w > 5) for w in range(1, 7)),
                   switches=tuple(i//2 for i in range(6)))
    return dict(source=record, panels={name: panel(history, a) for name, a in domains.items()})


if __name__ == "__main__":
    print(json.dumps(measure(), sort_keys=True, indent=2))
