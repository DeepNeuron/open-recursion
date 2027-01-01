# ANABASIS-015 · The Geometry of Justified Forgetting

[014](https://github.com/DeepNeuron/open-recursion/pull/473) proposed 278
smaller archives that preserve two kinds of future reasoning. When may a
reader trust those assumptions enough to let the missing evidence go?

**Checking two operations separately can give exactly the wrong answer.**
Union and cancellation each approve all 278 proposals alone. A language
that can compose them defeats every one. Yet two well-chosen measurements
can sometimes certify a safe deletion while 16 operation pairs remain
possible. What must persist is an upper bound on future expressiveness.

[Hypothesis](../../hypotheses/H-9331.yaml) · [Plan](../../prereg/PRE-9331.yaml) ·
[Report](report.json) · [Empty-support check](sensitivity.json)

## The example that breaks separate audits

Three input slots A, B and C are either on or off. We recorded all seven
nonempty combinations. The response always copied C. Proposal 191 in
[the panel](proposals.txt) keeps only these rows.

| Active slots | Recorded response |
|---|---:|
| A | 0 |
| A and B | 0 |
| C | 1 |

Union (OR) alone leaves only C. If B contributed, A and B would activate
the output. Cancellation (XOR) alone also leaves only C. A is ruled out
by its pulse, so the second row rules out B.

Allow nested expressions. The reader can now construct A AND C as
(A OR C) XOR (A XOR C), then form C XOR (A AND C). This rival agrees
with every retained response. When A and C are on together it gives
zero, although the missing observation said one. A future explanation
can become admissible solely because the record of its failure vanished.

## What a certificate must establish

A language is a set of response functions. Its support on an archive is
the subset that fits every row. For a proposed deletion, call a function
dangerous if it fits the retained observations but fails an original one.

A transcript licenses a deletion exactly when **no language consistent
with that transcript admits a dangerous function**. The auditor can stop
before naming the language. Restricting a certified language later is
safe. Adding even one dangerous expression can invalidate the decision.

The auditor receives reset, projections A, B and C, and two unknown
zero-preserving binary operations. Any finite composition is allowed.
The output at 00 is supplied as zero. A query reliably reveals one of
01, 10 or 11 for one operation. These six unknown bits give 64 ordered
pairs. The stable model assumes future expressions remain inside that
closure. No experiment here certifies that assumption from current
behavior alone. If later expansion is unrestricted, preserve the rows.

### A sharp two-question result

Ask both operations about 11. If both outputs are one, the possible
tables for each are AND, OR and the two projections. They are monotone,
and so is every nested expression. Each 014 proposal already preserves
all monotone explanations. These two answers certify it, even though
four possibilities remain per operation.

One answer can never certify such a deletion. A positive answer can
come from OR with an untested XOR partner. A negative answer at 11 can
come from XOR with OR. A negative answer at 01 or 10 can come from AND
with XOR. All three pairs generate OR and XOR. Together they interpolate
any consistent labels on a finite set of distinct nonempty patterns.
The proof constructs a function that activates on a single chosen
pattern, then uses it to change one answer at a time. This also proves
the impossibility under unrestricted future expansion.

## Frozen experiment

[Registration](https://github.com/DeepNeuron/open-recursion/commit/00e4403efc736401b61d8bd1c90d5aa383f28498)
preceded the [frozen panel and decision trees](https://github.com/DeepNeuron/open-recursion/commit/9e09269e2b5c8dbdd000d10f1396c2d44e4b41e5).
Each proposal pairs one archive with its retained subset. No real
records are deleted. The task is to decide preservation of possible
explanations. It makes no claim about legal, personal or historical value.

[Search](policy.py) minimizes worst-case query count, then total queries
over the remaining operation pairs within that depth budget, then query
index. A leaf must be unanimous. [Replay](verify.py) builds the closures
again using explicit tuples instead of packed truth tables, checks all
completions of every transcript, and enumerates fixed audit subsets.
A [separate cost recursion](../../tests/test_anabasis015.py) checks the
optima. Same author across methods. No external replication is claimed.

| All 278 proposals × 64 pairs | Result |
|---|---:|
| Correct audit decisions | 17,792 / 17,792 |
| Approved deletions under stable closure | 9,496 |
| Decisions before six questions | 13,584 |
| Early approvals | 7,392 |
| Approvals with multiple distinct languages still possible | 7,212 |
| Separate-operation approvals | 10,848 |
| Unsafe approvals among those | 1,352 |
| Joint OR and XOR rejections | 278 / 278 |
| Adaptive versus fixed worst case | 6 vs 6 |
| Adaptive versus fixed mean, equally enumerated cases | 3.75 vs 6 |

The 64 pairs yielded seven distinct languages. The 278 archives yielded
two distinct decision problems. For 248 proposals, 32 of 64 pairs were
safe. For the other 30, 52 were safe. Both adaptive trees cost 240
queries across their 64 worlds. Every fixed subset needed six entries
to decide all worlds correctly. These counts are not a prior about
future mathematical development.

### What an approval can hide

The registered metric counts equal empty supports as preserved.
In **684** approvals the actual language had no explanation before or
after deletion. A [supplemental check](sensitivity.py) found 38 more
where another live language had empty support. Requiring every live
language to retain a nonempty explanation leaves **6,670 early approvals**
and 2,104 full-information approvals at the frozen stopping points.
This diagnostic does not change the registered decision rule or optimize
a new one. Preservation is only one reason a person might require a record.

## Reproduce

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run

```sh
bash research/anabasis015/check.sh
python -m pytest tests/test_anabasis015.py -q
```

Pass the absolute path of the trusted [014 directory](https://github.com/DeepNeuron/open-recursion/tree/7460e74106b462f34e45d77158270c6bdb71ba08/research/anabasis014)
as the script's only argument to regenerate the proposals. The default
replay uses the committed panel. [Extraction](extract.py) checks the
encoder digest and selection commitment. Each hex column is a set of
rows, with bit 2(x−1)+b for input mask x and output b. In the frozen
trees, digits are query indices in preorder, low branch first. Y means
preserved, N means reject.

[Composition.lean](Composition.lean) proves interpolation and the
omission witness. [License.lean](License.lean) verifies the certificate
criterion, restriction and expansion results, two-answer certificate and
one-answer obstruction. [link.py](link.py) supplies the seven computed
language extensions to Lean, which recomputes compatibility for all 278
proposals and checks both literal trees and query totals against the
resulting decision profiles. Graph-free truth-table enumeration, mapping
of worlds to closures, extraction, search optimality and aggregate
counts are Python checks. The proofs do not establish that any physical
future will respect a measured restriction.
