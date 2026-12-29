"""Summarize one fixed-cadence log. No inference about subjective thought."""
import json
import sys


def read(record):
    tick = record["tick_ms"]
    trace = record["through_lock"]
    post = record.get("after_lock", [])
    if type(tick) is not int or tick <= 0:
        raise ValueError("tick_ms must be a positive integer")
    if type(trace) is not list or len(trace) < 2 or trace[0] is None or trace[-1] != 0:
        raise ValueError("require an observed start and a final lock at zero")
    if type(post) is not list or any(type(x) is not int or x not in (0, 1)
                                     for x in trace + post if x is not None):
        raise ValueError("entries must be 0, 1 or null")
    t = len(trace) - 1
    wait = record.get("blocked_ticks", 0)
    if type(wait) is not int or not 0 <= wait <= t:
        raise ValueError("blocked_ticks must count disjoint blocked intervals")
    samples = [(i, x) for i, x in enumerate(trace) if x is not None]
    up = down = high = 0
    for (i, x), (j, y) in zip(samples, samples[1:]):
        up += x < y
        down += x > y
        high += j-i - ((j-i) - (x != y)) % 2
    dwell = trace.count(1)
    missing = trace.count(None)
    last_possible = max((i for i, x in enumerate(trace) if x != 0), default=-1)
    last_known = max((i for i, x in samples if x == 1), default=-1)
    lo = up + down
    extra = (high-lo)//2
    later = [0] + [x for x in post if x is not None]
    return dict(elapsed_ms=t*tick, blocked_ms=wait*tick,
                unblocked_ms=(t-wait)*tick, missing=missing,
                observed_switches=lo, switches_min_max_step=[lo, high, 2],
                entries_range=[up, up+extra], returns_range=[down, down+extra],
                losing_dwell_ms=[dwell*tick, (dwell+missing)*tick],
                final_stable_ms=[(t-last_possible-1)*tick, (t-last_known-1)*tick],
                post_lock_observed_edits=sum(x != y for x, y in zip(later, later[1:])))


if __name__ == '__main__':
    print(json.dumps(read(json.load(sys.stdin)), indent=2, sort_keys=True))
