# PARALLAX — The Geometry of Epistemic Freshness

[Eshaan Jain](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8288405804)
asked what happens when someone presents receipt 1 alone after the client
has issued receipt 2. [VoiceScapee](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8288545164)
emphasized that the record still supports what it established when issued.
The [January delivery suite](README.md) tests how to issue receipts. This
optional profile tests what a checker may say when an old receipt resurfaces.

## One receipt, three presentations

For the same open read, the first delivery contains A twice. It earns one
selection. A later B withdraws it. Keep the historical answer in every row.

| Evidence available to the checker | At issuance | Current finding at the requested cutoff | A scope |
| --- | --- | --- | --- |
| Receipt 1 alone | A selected | Unestablished | Unknown |
| Receipt 1 plus the client's retained conflict | A selected | Conflict | Unknown |
| Receipt 1 plus independent confirmation that the log through the cutoff still contains only A | A selected | A selected | Latest application |

In the first row the checker cannot tell whether B arrived. In the second
row forgetting B would let a presenter roll back what the client already
knows. Both rows withhold scope for different reasons. In the third row
the evidence covers a **named cutoff**. Using the result at a later cutoff
requires fresh evidence.

A contradiction persists because this fixture only appends trusted
selections for one read. It has no mechanism for deleting or adjudicating
a selection. A different read has its own history. An incompatible
checkpoint produces `inconsistent` and grants neither scope.

## Run and compare

Run from the repository root with Python 3.10+. Keep the original January
commands for the 51 delivery traces. These commands exercise 19 presentation
cases at each of the three epoch orderings, for 57 additional comparisons.

```sh
suite=research.parallax.irrecoverable.january.suite
python -m "$suite" --freshness
python -m "$suite" --freshness --inputs > presentations.json
python -m "$suite" --freshness --reference > reference.json
python -m "$suite" --freshness --compare reference.json
# Replace reference.json with the output of an independent adapter.
bash research/parallax/irrecoverable/january/check.sh
```

The last command also runs Lean 4.19.0 and pytest. The comparator reports
every missing, extra or different trace alongside matches. A mismatch
includes the differing fields. Report the trace ID and both findings.

### Adapter contract

Each trace starts from a fresh fixture for task-7, revision 7, the named
reader, r1 and the supplied A/B epochs. Outcomes remain COMPLETED with three
searches on each branch. Only the findings are returned in this profile.

- `presentation.batches` is the trusted evidence prefix recorded at issuance,
  scoped to that fixture. The presenter can choose which valid receipt to
  show. Authenticating it is outside this model. A presenter-supplied
  `claimed_head` carries no authority.
- `verifier.retained` is the checker's local prefix for the same stream,
  possibly empty. Each string is one delivery. Preserve batch boundaries.
  For example, `["AA"]` and `["A","A"]` issued different receipt histories.
- `verifier.head` is null or an independently supplied checkpoint. It carries
  the full ordered batches to make exact prefix comparison possible offline.
  It can certify a selection only for the requested stream and exact cut
  and must extend both the issuance and retained prefixes. A cut is an
  observation identifier, independent of log length or epoch height.
  An unrelated checkpoint supplies no coverage for this query.
- With no applicable checkpoint, use the longer compatible prefix to
  identify a known conflict. Otherwise withhold a current selection.
  Incomparable prefixes are inconsistent. All three nonselecting outputs
  leave both scopes unknown.

An adapter should obtain verifier state independently of the presenter.
The offline inputs package both roles for replay. They are **not** a
trusted transport. A deployment that lets the holder populate both fields
would defeat the distinction.

The standalone case returns this entry.

```json
{
  "freshness/standalone/3-8": {
    "stream": "task-7/commit-reader/r1",
    "as_of": "cut-2",
    "at_issue": "A",
    "current": "unestablished",
    "scope": {"A": "unknown", "B": "unknown"}
  }
}
```

## What the proofs establish

[Freshness.lean](Freshness.lean) reuses the January grade, verifies the
two findings in [each row](freshness.json), and proves the following.

1. A standalone positive receipt identifies its issuance grade. Every
   selected prefix admits a conflicting continuation. Even the final
   receipt count cannot distinguish `["AA","A"]` from `["AA","B"]` when
   only the first receipt is visible.
2. The historical grade is invariant under presentation. A known conflict
   persists under append-only extension. A compatible checkpoint can
   withdraw A, but it cannot flip A directly to B for that read.
3. In this checker a positive current selection requires a matching head
   extending both prefixes and selecting that side. If the head really is
   complete at the requested cut, replay returns that cut's grade.
4. **Completeness cannot certify itself.** The same head can be complete
   in one history and omit a later B in another. A checker seeing only
   that head cannot distinguish those worlds.

The [tests](../../../../tests/test_january_freshness.py) include a deliberate
failure of the completeness premise. A truncated head accepted as trusted
can produce a false positive if the client has no contrary evidence.
The tests also compare the implementation with a separate enumeration of
possible continuations across 1,536 combinations of deliveries, prefixes and checkpoint availability.
The enumeration and implementation share an author.

These offline checks assume valid candidates, trusted receipts, a fixed
read and a trusted source of completeness at the named cut. They do not
prove Python correctness, authenticate evidence, establish wall-clock
freshness, change A2A or authorize action. Codex (GPT-6) assisted with the
model, fixtures, code, tests and writing. External reproduction remains open.
