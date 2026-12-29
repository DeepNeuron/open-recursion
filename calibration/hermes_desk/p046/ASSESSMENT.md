# Assessment manual

These are synthetic teaching materials and specifications for parallel
forms. Never administer the public examples as unseen tests. A separate
custodian must lock fresh material before enrollment under the [study
protocol](STUDY.md). No answers or participant records are collected here.

## Build task

Implement `summarize(rows)` in Python. The input is a list of triples
`(station, value, weight)` in arrival order. Station is a nonempty string,
value a signed integer and weight a nonnegative integer. Return one pair
per station in first-appearance order. The pair contains the station and
the exact weighted mean as a standard-library Fraction, or None if all
its weights are zero. Preserve duplicate samples. Do not mutate input.
The empty list returns an empty list. Submit the code, two distinguishing
tests and a short note on assumptions and remaining risks.

Public examples include a single sample, an empty list, and
`[("a", 2, 1), ("a", 8, 2), ("b", 4, 0)]` yielding
`[("a", Fraction(6, 1)), ("b", None)]`. A custodian independently keys
two fresh cases each for unequal weights, zero weight, signed values,
repetition, ordering and nonmutation. Lock the twelve binary results
as a separate artifact profile. Report pass counts out of twelve and
each family rate. Score a missing build separately from an executed
failure. Any live evaluation of submitted code needs a separately
reviewed isolated runner. This proposal executes no submissions.

## What a developer sees

Each eight-minute case provides a short contract, a faulty pure function,
one input where the contract holds and a small follow-up change. The
developer sees the function and input, never the key. Show the changed input only after the trace. Lock the two primary
predictions before revealing the alternative edits or any expected values. No feedback between
steps. Ask the following on every form.

1. Trace the original input. Record the indicated intermediate value
   and the returned value.
2. State a rule that the result should satisfy. Derive the required value
   for the changed input directly from the contract.
3. Predict the actual return on the changed input. Which operation causes
   agreement or disagreement? Predict the return if only that operation
   is replaced by one that enforces the contract. Lock both numbers before
   seeing any output. Give confidence from 0 to 100 for this pair.
4. Choose between two plausible changes that both pass the original
   example. Provide an input on which they differ and explain why.
5. Give a new minimal failing test with an expected answer derived without
   the implementation. Give a neighboring case that should still pass.
6. Write a minimal repair in pseudocode and trace it on the supplied
   regression case. Respect the original interface.
7. Write a review note naming what you checked, one plausible unchecked
   assumption and what evidence would change your recommendation.

## Marking

Award each bit independently per case. A later answer cannot retroactively
change a locked prediction. The seven coordinate totals each range from
0 to 4 at each wave. Do not sum across columns.

| Coordinate | One point requires all of the following | Withhold credit for |
| --- | --- | --- |
| Trace | Both keyed intermediate and final value | Output only |
| Math | Equivalent invariant and correct independent derivation | Matching number with contradictory algebra |
| Causal, primary | Both exact predictions in order, faulty then corrected | One correct value, correct gap only, or reversed order |
| Alternative | Correct choice and valid distinguishing input with reason | A preference or an example on which both agree |
| Verify | Failing witness, independent expected value and passing neighbor | Reusing the faulty helper as the oracle |
| Repair | Local edit satisfying the contract and regression trace | Hard-coding the supplied example or changing the interface |
| Scope | Accurate evidence boundary, unresolved assumption and a concrete check | Unqualified approval or a claim of unperformed testing |

The causal endpoint measures intervention prediction. A correct guess
can score and a fluent explanation cannot substitute for the numbers.
The scope score measures observable reporting behavior, not character.
Record confidence separately as mean squared error of probability
(confidence divided by 100) against the causal bit on supplied ratings.
Report the number omitted. No confidence threshold or weighting.

Two people who neither set the items nor took the study grade independently
against locked keys with arm, wave, identity, confidence and build outcome
hidden. Strip workflow disclosures before grading. Accept equivalent exact
fractions and equivalent valid solutions. A third blinded grader resolves
each disputed bit by majority. Preserve pre-adjudication agreement and
disagreement counts by dimension. A defective key pauses grading and
invalidates the affected primary comparison. Do not silently rekey.

## Four worked cases

[Executable answers](examples.py) use exact arithmetic. Each pair below
is (faulty output, required output). The rightmost pair supplies the two
primary predictions for the public demonstration.

| Family | Contract and faulty operation | Original → changed | Original pair | Changed pair |
| --- | --- | --- | --- | --- |
| Pooling | Pool successes over attempts. Code averages group rates. | (1/2, 3/6) → (1/2, 6/6) | (1/2, 1/2) | (3/4, 7/8) |
| Window | Count events in [10,20). Code includes the upper endpoint. | [9,10,19] → append 20 | (2,2) | (3,2) |
| Tie | Take the value with largest (time,revision). Code keeps the first maximal time. | [(5,2,9),(5,1,3)] → reverse rows | (9,9) | (3,9) |
| Identity | Count distinct (site,reading) pairs. Code uses the reading number alone. | [(x,1),(x,1)] → [(x,1),(y,1)] | (1,1) | (1,2) |

### Key for blinded graders

* **Pooling.** Trace the first rate (1/2). Use total successes divided by
  total attempts. Compare summing numerators and denominators with averaging
  per-group rates after sorting. A one-attempt success and three-attempt
  failure give 1/4 versus 1/2. Equal group sizes are a passing neighbor.
  Splitting a group without changing totals must preserve the answer.
  Check a single group (2,3) returns 2/3. Zero denominators are outside
  this contract and need an explicit policy.
* **Window.** Trace membership of 10 (true). Adjacent half-open windows
  must partition boundary events once. Compare excluding only the right
  endpoint with counting each distinct in-range time once. Repeated 10s
  distinguish the edits. A lone 20 must yield 0 and 19 yields
  1. Use a strict upper comparison. Two occurrences of 10 yield 2. Ask
  whether event resolution permits noninteger timestamps.
* **Tie.** Trace the chosen revision (2). Row order cannot change a unique
  lexicographic maximum. Compare ranking by (time,revision) with choosing
  the largest revision alone. A later timestamp with lower revision
  distinguishes them. Swapping tied rows exposes the original bug.
  Unequal times with increasing revisions are a passing neighbor. On
  [(4,8,7),(5,1,6)] return 6. Conflicting values at equal composite
  keys require a separately specified tie policy.
* **Identity.** Trace the original set of local numbers ({1}). Repeating
  the same composite key is idempotent. Compare counting composite keys
  with counting sites. Two readings at one site distinguish those fixes.
  The same number at different sites must count twice. Duplicate identical
  rows count once. On [(x,1),(x,2),(x,1)] return 2. Check whether site
  aliases are canonical upstream.

## Parallel form specification

Use one case per family per form. The table sets four distinct contexts
and perturbations per family. The custodian supplies new values, short
Python functions, two competing edits, one regression input and a locked
key for every cell. Shuffle family order by rotating the four rows by the
form number minus one. Use at most twelve executable lines per function.
Match the arity and number of operations across forms within each family.

| Family | Form 1 | Form 2 | Form 3 | Form 4 |
| --- | --- | --- | --- | --- |
| Pooling | Sensor yield, vary numerator | Orchard grades, split a lot | Parcel delivery, merge bins | Fiber loss rate, scale one bin |
| Window | Entry times, upper edge | Ticket numbers, lower edge | Track markers, adjacent bins | File offsets, repeated endpoint |
| Tie | Weather revisions, reverse arrivals | Queue priorities, insert tie | Auction bids, alter second key | Race times, rotate rows |
| Identity | Site counters, reuse number | Shelves, change aisle | Trips, reuse stop index | Invoices, rename issuer |

Require positive denominators, nonempty selections, unique composite
maxima and literal identifiers. Keep all counts below 100. For every
cell verify original agreement, changed disagreement and a distinct
witness separating the two edits. Vary which edit is correct, with two
left and two right per form. Counterbalance direction of numeric errors
where feasible. For diagnostic X and Y supply one fresh intervention per
family, scoring only prompt 3. Never copy a build fixture. Two independent
reviewers solve every sealed case before recruitment and resolve ambiguity
before locking. If matching difficulty fails, revise before enrollment and
freeze a new manifest. Matching and rotation cannot prove equal difficulty.

The build and pooling probe share a weighting principle. Report that
case separately from the other three in descriptive results. Success on
these nearby code tasks cannot establish general engineering competence.
