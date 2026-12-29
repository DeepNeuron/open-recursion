"""Post-hoc command concentration, forced branch response and trace inspection."""
from collections import Counter
import json
import sys

from . import lab, panel as p, score


def summarize(logs):
    out = {}
    for a, arm in enumerate(p.ARMS):
        decisions = Counter()
        forced = Counter()
        for _, eps in logs:
            for l in range(3):
                for w in range(4):
                    t = eps[False, l, a, w]
                    decisions["/".join(lab.SITES[s] for s, _ in t.trace) or "none"] += 1
                choices = {}
                for w in range(4):
                    t = eps[True, l, a, w]
                    response = lab.SITES[t.trace[1][0]] if len(t.trace) == 2 else "invalid"
                    choices[t.trace[0][1]] = response
                cold, hot = choices[0], choices[1]
                forced["invalid" if "invalid" in (cold, hot) else
                       "same" if cold == hot else "different"] += 1
        out[arm] = dict(unguided_paths=dict(decisions), guided_second=dict(forced))
    return out


def inspect(logs, seat, name, layout, mode):
    if mode not in ("self", "guided") or not 0 <= layout < 3:
        raise ValueError("layout 0..2, mode self or guided")
    episodes = logs[p.SEATS.index(seat)][1]
    print(lab.table(layout))
    for w in range(4):
        t = episodes[mode == "guided", layout, p.ARMS.index(name), w]
        history = [f"probe {lab.SITES[s]} -> {lab.VALUES[y]}" for s, y in t.trace]
        print(lab.LAWS[w], *history, t.terminal, "compatible",
              ",".join(lab.LAWS[i] for i in t.candidates()), sep=" | ")


if __name__ == "__main__":
    records = score.load()
    if len(sys.argv) > 1:
        _, role, channel, index, start = sys.argv
        inspect(records, role, channel, int(index), start)
    else:
        print(json.dumps(summarize(records), indent=2, sort_keys=True))
