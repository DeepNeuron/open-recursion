"""Optional comparison with Chamudu's test helpers. See README for the pinned checkout."""
from collections import Counter
from itertools import product

from a2a_skill_outcome.record import OutcomeStatus, dump_record
from test_end_to_end import stored, updater
from test_retry import SKILL

from .retry_scope import COMPLETED, PAIRS, Outcome, assess_scope


def compare(history, retry):
    live = updater()
    for app in history:
        live.record(SKILL, OutcomeStatus[app.status], usage={"search": app.searches})
    snapshot = dump_record(live.outcomes)
    restored = updater(task=stored(snapshot))
    before, expected_live, expected_restored = assess_scope(history, retry)

    def check(instance, expected):
        outcome, = instance.outcomes
        # Protobuf Struct can return an integral search count as a float.
        if outcome.status.name != expected.status or outcome.usage != {"search": expected.searches}:
            raise AssertionError((history, retry, expected, outcome))
        return outcome.status

    check(live, before)
    for instance in (live, restored):
        instance.retry(SKILL, OutcomeStatus[retry.status], usage={"search": retry.searches})
    return snapshot, check(live, expected_live), check(restored, expected_restored)


if __name__ == "__main__":
    for name, histories in PAIRS.items():
        left, right = (compare(h, COMPLETED) for h in histories)
        if left[0] != right[0] or left[1] == right[1] or left[2] != right[2]:
            raise AssertionError((name, left, right))
        print(f"{name}: identical dumps, different uninterrupted statuses, same restored status")

    statuses = ("COMPLETED", "FAILED", "PARTIAL")
    counts = Counter()
    for size in range(1, 5):
        for prefix in product(statuses, repeat=size):
            history = [Outcome(status, 1) for status in prefix]
            for result, extra in product(statuses, (0, 1)):
                _, live, restored = compare(history, Outcome(result, extra))
                counts[live != restored] += 1
    print(f"{sum(counts.values())} comparisons matched the model. "
          f"Restore changed {counts[True]} skill statuses.")
