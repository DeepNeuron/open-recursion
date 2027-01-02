"""Registered comparison and replay over the 30 relabeling classes."""
from collections import Counter
import json

from .policy import calendar, plan, schedules
from .independent import oracle, replay


def study():
    classes = list(schedules())
    assert len(classes) == 30
    summary = []
    gaps = []
    wins = []
    for delay in range(6):
        retrospective, online, minima = Counter(), Counter(), Counter()
        for questions in classes:
            check = oracle(questions)
            solve = plan(questions, delay)
            best = 7
            for mask in range(64):
                times = calendar(mask)
                hindsight, possible = check(times, delay)
                policy = solve(mask)
                assert possible == (policy is not None), (questions, times, delay)
                if hindsight:
                    retrospective[len(times)] += 24
                if possible:
                    online[len(times)] += 24
                    best = min(best, len(times))
                    replay(policy, questions, times, delay)
                    wins.append((len(times), delay, questions, times))
                elif hindsight:
                    gaps.append((len(times), delay, questions, times))
            assert best <= 6
            minima[best] += 24
        summary.append(dict(delay=delay, hindsight=dict(retrospective), online=dict(online),
                            minima=dict(minima)))
    def case(key):
        size, d, qs, ts = key
        return dict(writes=size, delay=d, questions=qs, times=[i+1 for i in ts])
    return dict(summary=summary, schedules=720, calendars=64, trials=720*64*6,
                optimal=case(min(wins)), first_gap=case(min(gaps)) if gaps else None,
                gap_count=24*len(gaps), representative_replays=len(wins)*24)


if __name__ == "__main__":
    print(json.dumps(study(), indent=2, sort_keys=True))
