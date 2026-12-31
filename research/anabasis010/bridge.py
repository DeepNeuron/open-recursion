"""Supplementary 009 pulse task. Recreate the inner stream from positions alone."""
import json

if __package__:
    from . import relay, transfer
else:
    import relay, transfer


def pulse_total(policy, outer, scene):
    total = 0
    for _ in outer:
        output, scene = relay.request(policy, scene)
        for _ in output:
            total += 1
    return total


def check():
    # Each demonstration is discarded before the first outer mark. A new
    # mark only triggers a request. No count or original stream is sent.
    rows = []
    for p in transfer.frozen():
        misses, cases = 0, 0
        for y in range(33):
            scene = relay.expose(p, (i % 2 for i in range(y)))
            for x in range(33):
                cases += 1
                misses += pulse_total(p, range(x), scene) != x*y
        rows.append(dict(cases=cases, misses=misses))
    return rows


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
