# Four practice cases for reviewers

Use these public examples to audit the [rubric](ASSESSMENT.md). For each
case work through the seven prompts in the manual. Predict both outputs
before opening the proposed edits. No responses are collected. The
[reference values](examples.py) are public, so these cases cannot serve
as hidden assessments.

## 1 · Combine two reports

Each group contains successes and attempts. Return total successes
divided by total attempts. Both denominators are positive.

```python
from fractions import Fraction

def rate(groups):
    rates = [Fraction(n, d) for n, d in groups]
    return sum(rates) / len(rates)
```

Start with [(1, 2), (3, 6)]. Trace the first rate. Change the second
group to (6, 6). Predict the current and contract outputs. Check your
proposed repair on [(2, 3)].

<details><summary>Compare two proposals</summary>

A. Sort groups by size before taking the arithmetic mean of their rates.

B. Sum successes and attempts separately before forming a fraction.

Which would you accept? Find a smaller example than the original that
tells them apart. Explain why splitting a report should preserve the rate.

</details>

## 2 · Count timestamps

The interval includes 10 and excludes 20. Duplicates count separately.

```python
def count(events):
    return sum(10 <= t <= 20 for t in events)
```

Start with [9, 10, 19]. Trace the membership of 10. Append 20. Predict
the two outputs. Check the repair on [10, 10].

<details><summary>Compare two proposals</summary>

A. Use a strict upper bound.

B. Use a strict upper bound and count each distinct time once.

What kind of example passes the boundary test but distinguishes these edits?

</details>

## 3 · Select the latest revision

Rows are (time, revision, value). Select the value with the largest
(time, revision) pair in lexicographic order. The maximum is unique.

```python
def latest(rows):
    return max(rows, key=lambda r: r[0])[2]
```

Start with [(5, 2, 9), (5, 1, 3)]. Trace the selected revision.
Reverse the rows. Predict both outputs. Check the repair on
[(4, 8, 7), (5, 1, 6)]. Python's max keeps the first row on a tie.

<details><summary>Compare two proposals</summary>

A. Choose the largest revision regardless of time.

B. Choose the largest time and then the largest revision at that time.

Can both pass the reversed example? Design a test where they disagree.

</details>

## 4 · Distinguish local identities

Count distinct readings. A reading number is unique within a site and
can recur at a different site. Repeated copies of a pair count once.

```python
def readings(rows):
    return len({number for site, number in rows})
```

Start with [("x", 1), ("x", 1)]. Trace the set. Change the second site
to "y". Predict both outputs. Check the repair on
[("x", 1), ("x", 2), ("x", 1)].

<details><summary>Compare two proposals</summary>

A. Count the distinct (site, number) pairs.

B. Count distinct sites.

Which extra test would catch a repair that passed the first two examples
for the wrong reason?

</details>
