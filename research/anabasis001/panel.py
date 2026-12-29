"""ANABASIS-001. Exact, deterministic binary forecast comparisons."""
from fractions import Fraction as Q
from itertools import product
import json
from typing import NamedTuple


def words(n):
    return product((0, 1), repeat=n)


def replay(xs):
    return Q(xs.count(1) + 1, len(xs) + 2)


def stream(xs):
    p = Q(1, 2)
    for t, bit in enumerate(xs):
        p += (bit - p) / (t + 3)
    return p


def window(xs):
    return replay(xs[-11:])


def fork(predict, xs):
    return predict(xs + (0,)), predict(xs + (1,))


def mse(left, right):
    return sum((x - y) ** 2 for x, y in zip(left, right, strict=True)) / len(left)


class Profile(NamedTuple):
    now: Q
    probes: tuple
    future: tuple

    def features(self):
        return {
            "current": self.now,
            "post_one": self.probes[1],
            "paired": self.probes,
            "current_plus_one": (self.now, self.probes[1]),
            "tenths": tuple(round(p, 1) for p in self.probes),
        }


def profile(predict, xs):
    return Profile(predict(xs), fork(predict, xs),
                   tuple(predict(xs + suffix) for suffix in words(3)))


def matched():
    pairs = set()
    errors = drift = count = responsive = 0
    total = Q()
    for size in range(11):
        for xs in words(size):
            a, b = fork(replay, xs), fork(stream, xs)
            count += 1
            errors += replay(xs) != stream(xs) or a != b
            total += mse(a, b)
            pairs.add(a)
            responsive += a[0] != a[1]
            drift += replay(xs) != window(xs) or a != fork(window, xs)
    return {
        "histories": count, "disagreements": errors, "distinct_pairs": len(pairs),
        "responsive": responsive, "response_mse": str(total / count),
        "window_disagreements": drift,
        "window_disagreements_at_12": sum(replay(x) != window(x) for x in words(12)),
    }


def comparisons():
    # Canonical representatives only. History order is reversed across sides.
    histories = [(0,) * (n - k) + (1,) * k for n in range(11) for k in range(n + 1)]
    logs = [profile(replay, xs) for xs in histories]
    streams = [profile(stream, xs[::-1]) for xs in histories]
    for i, a in enumerate(logs):
        left = a.features()
        for j, b in enumerate(streams):
            right = b.features()
            yield i, j, a.future == b.future, {k: v == right[k] for k, v in left.items()}, (
                (a.now - b.now) ** 2, mse(a.probes, b.probes), mse(a.future, b.future)
            )


def nearest(rows, column):
    best = min(row[column] for row in rows)
    errors = [row[2] for row in rows if row[column] == best]
    return sum(errors) / len(errors)


def report():
    by_query = {}
    confusion = {}
    positives = total = 0
    for i, j, same, predictions, distances in comparisons():
        total += 1
        positives += same
        for name, predicted in predictions.items():
            cells = confusion.setdefault(name, {"false_matches": 0, "false_splits": 0})
            cells["false_matches"] += predicted and not same
            cells["false_splits"] += same and not predicted
        if i != j:
            by_query.setdefault(i, []).append(distances)
    loss = {}
    for column, feature in enumerate(("current", "paired")):
        risk = sum(nearest(rows, column) for rows in by_query.values()) / len(by_query)
        loss[feature] = str(risk)
    return {
        "matched": matched(), "comparisons": total, "future_matches": positives,
        "errors": confusion, "nearest_future_mse": loss,
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
