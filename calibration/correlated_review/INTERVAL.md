---
class: descriptive
status: proposed
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  date: "2026-12-17"
  limitation_origin: unknown
  notes: Synthetic example for ericwithac by the author of the proposal and scorer.
---

# When family IDs affect a bootstrap interval

The [proposed analysis](README.md#scoring-and-interpretation) compares a
challenge that cites evidence with one that only names the disputed row.
In this synthetic example the cited challenge has **7 wins, 2 losses and
15 ties**. Its mean advantage is 5/24 in both rows below. Swapping two
family IDs changes which family a given random draw selects.

| Synthetic assignment | Means ≤ 0 out of 10,000 | Interval | Interpretation |
| --- | ---: | --- | --- |
| Original | 244 | [1/24, 10/24] | `supports` |
| Two IDs exchanged | 261 | [0, 10/24] | `inconclusive` |

The lower endpoint is the 250th smallest mean. The two counts fall on
opposite sides of that rank. Sorting the input rows differently has no
effect because the tool sorts IDs within each cell before drawing.

## Reproduce the calculation

Each number is one family's `correct(cited) − correct(bare)` on its
altered report. List the 12 cells in the tool's sorted order by rule,
direction and focal reviewer. The first cell is `cutoff`, `extra`, `A1`.
Assigning `f00` to the second family and `f01` to the first changes
only the first cell, from `(0, 1)` to `(1, 0)` in sorted ID order.

```pycon
>>> from calibration.correlated_review.study import contrast
>>> groups = [[f"f{i:02d}", f"f{i+1:02d}"] for i in range(0, 24, 2)]
>>> original = [(0, 1)] * 3 + [(-1, 1)] * 2 + [(1, 1)] + [(0, 0)] * 6
>>> exchanged = [(1, 0)] + original[1:]
>>> def summary(rows):
...     scores = {k: d for ids, pair in zip(groups, rows) for k, d in zip(ids, pair)}
...     result = contrast(groups, scores)
...     assert (result["wins"], result["losses"], result["ties"]) == (7, 2, 15)
...     assert result["mean"] == 5/24
...     return result["interval"], result["interpretation"]
>>> summary(original) == ([1/24, 10/24], "supports")
True
>>> summary(exchanged) == ([0, 10/24], "inconclusive")
True

```

To check the counts in the table, replay the same draws with Python 3.12.
Include the seven constant cells because their calls also advance the
random generator.

```pycon
>>> from random import Random
>>> def count_nonpositive(rows):
...     rng = Random(41)
...     return sum(sum(rng.choice(pair) for pair in rows for _ in pair) <= 0
...                for _ in range(10_000))
>>> count_nonpositive(original), count_nonpositive(exchanged)
(244, 261)

```

## Why the underlying distribution is unchanged

Two draws with replacement from a cell `(a, b)` have four equally likely
ordered sums, `2a`, `a+b`, `b+a` and `2b`. Exchanging the IDs just permutes
these four outcomes. The seven constant cells always contribute 2 in
total. That leaves 4⁵ = 1,024 equally likely choices to check by counting
each ordered draw, including repeats.

```pycon
>>> from itertools import product
>>> def exact_sums(rows):
...     fixed = sum(a + b for a, b in rows if a == b)
...     choices = [[a+a, a+b, b+a, b+b] for a, b in rows if a != b]
...     return sorted(fixed + sum(draw) for draw in product(*choices))
>>> totals = exact_sums(original)
>>> totals == exact_sums(exchanged), len(totals), sum(x <= 0 for x in totals)
(True, 1024, 26)

```

The exact share at or below zero is 26/1,024, about 2.54%. I chose a
case close to 2.5% to illustrate finite sampling variation. This says
nothing about how often a label would change in practice.

Keep the committed IDs and report the specified interval alongside the
counts and paired differences. The enumeration explains the example. It
does not replace the planned calculation or authorize a study. No model
was evaluated.

Run `python -m doctest calibration/correlated_review/INTERVAL.md` from
the repository root.
