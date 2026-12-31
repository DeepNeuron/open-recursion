# ANABASIS-014 · The Geometry of Ontological Foresight

[013](https://github.com/DeepNeuron/open-recursion/pull/471) showed why
keeping a verdict can destroy the evidence needed to revise it. What could
a reader have saved **before** it knew the language of the revision?

**A reader can protect a range of future interpretations by preserving the
distinctions they might need.** The harder result concerns the archive in
012. If cancellation remains possible, deleting even one of its ordinary
pulse records changes which pasts the reader can defend.

[Hypothesis](../../hypotheses/H-9330.yaml) · [Plan](../../prereg/PRE-9330.yaml) ·
[Result](../../results/RES-9330.yaml) · [Counts](report.json)

## The price of keeping two futures open

A present event responds to inputs A, B and C. Its current explanation is
simple. It copies C. Four observations support this.

| Inputs active | Response | Keep for monotone review | Keep for parity review | Keep for both |
|---|---:|---|---|---|
| A + B | 0 | yes | yes | yes |
| A + C | 1 | yes | yes | yes |
| B + C | 1 | yes | no | yes |
| A + B + C | 1 | no | yes | yes |

These are example optimal choices. Under monotonicity, adding an input
cannot silence an active response. The last row follows from the second.
Under parity, an odd number of contributing signals activates the response.
The middle two positive rows constrain different pairs. The parity of B+C
follows from the first two rows because A cancels. Yet all three pair rows
together cannot separate copying C from taking the parity of A and B.
The triple distinguishes them.

**Either specialist needs three rows. An undecided reader needs four.**
The old explanation can be right and still be an inadequate record.

## What the reader receives

The reader gets a fixed set of named slots, reliable simultaneous activation
masks and one output bit per distinct nonempty mask. The baseline is
silent. Some rows may be absent. The future reviewer can be any monotone
Boolean function or the parity of any subset, including reset. The two
families may explain an archive differently. We require at least one
explanation in each family, and refuse archives outside this domain.

A future answer is the exact set of response functions that agree with
the original observations. The test penalizes spurious explanations as
well as lost ones. It does not score whether one favored explanation
survives. Candidate functions need no interpretation at encoding time.

The [encoder](keep.py) knows two structural promises, the input order
and binary cancellation, and receives no truth tables, future query or
actual source labels. Its deduction rules are supplied by the experimenter.
It discovers which rows to keep for a given archive. Discovering those
structural promises from experience remains open.

## Selection

1. Keep every minimal positive and maximal negative mask under inclusion.
   Those rows force all the other monotone answers. Removing one would
   admit a new monotone explanation.
2. Start with all binary combinations of that boundary. In ascending mask
   order, keep a remaining row if its mask cannot yet be formed by XOR.
   Combine output bits with the same XOR. A dependent mask with a conflicting
   bit violates the admission rule.
3. Give the future reviewer only the retained observations, with no hints
   from their positions or from which observations were deleted.

Every adequate literal subset contains the boundary. Each additional
independent mask increases the dimension of its span by one. If a missing
mask lies outside the span, a parity rule can change there while agreeing
on the span. To see this, extend a basis of the span by that mask, complete
it to a basis, and flip just the new coordinate's value. Thus the cost is
the boundary size plus the rank still missing after the boundary.
The [oracle](score.py) also checks every subarchive directly.

## Results

[Registration](https://github.com/DeepNeuron/open-recursion/commit/86a77f74f96d5bfa93274cf5d1e55a61b7b3d8d6)
preceded the [encoder and selection commitment](https://github.com/DeepNeuron/open-recursion/commit/e738c389d1679c64e191f47125cab954b3d60363).
The digest covers every archive and each selection or rejection in order.
The later oracle enumerates the response words independently. Both programs
share an author. The split separates their inputs and execution, and is
not an external blind replication.

Of 2,187 three-slot archives, 537 passed both promises. The reviewers
comprised 19 monotone functions and eight parity functions with overlap.
The counts below are exhaustive for this finite domain.

| Method | Total rows | Archives losing exact joint support |
|---|---:|---:|
| Complete observations | 1,942 | 0 |
| Boundary alone | 1,104 | 358 |
| Parity basis alone | 1,486 | 154 |
| First rows in mask order, same budget as joint | 1,528 | 161 |
| Frozen joint selection | 1,528 | 0 |

All 537 selections attained the minimum cost. In 28 archives the joint
cost strictly exceeded both individual optima. In 278 archives it saved
at least one row. **All 278** changed support if the reviewer was instead
allowed any silent-baseline deterministic function. Flip the output of a
compatible truth table at one omitted mask to construct a witness.

- **Four inputs.** Across 24,720 cases the reader kept 93,698 of 110,325
  rows, compressed 15,532 cases and preserved both supports throughout.
  The panel covers up to five observed masks labelled by silence or one
  projection, counting each source separately. It is not exhaustive over
  arbitrary four-input label assignments.
- **Return to 012 and 013.** Across 200 labelled networks all 600 pulse
  rows were required. Each pulse activates its source and possibly later
  events. Working backward, a parity rule can realize any assignment to
  such rows. Flip just the missing pulse's answer to defeat a deletion.
  The [013 comparison](bridge.py) matched all 400 union and parity
  supports and preserved all 69 opportunities to reopen a wrong verdict.
  No assertion is made about the identity of a person behind a signal.

## What if the memory can be a code?

This is a different cost model. The three-slot panel contains 115 distinct
monotone answer sets, 51 parity answer sets and **186 joint profiles**.
With arbitrary fixed-length codes, two archives may share a code exactly
when every promised answer agrees. Seven bits cannot distinguish 186
profiles. Eight suffice given a shared codebook. Unrestricted review gives
537 distinct profiles, requiring ten bits.

The supplemental [codebook](codebook.py), implemented after scoring, indexes
the boundary and labelled XOR span without reading the future functions.
All 537 cases round-trip to the correct profile through one byte. The
decoder returns a representative archive. It cannot claim those were
the actual historical observations. The cost excludes the shared dictionary
and is not a file compression ratio or a claim about evidentiary provenance.

## Replay

From the repository root with Python 3.12, pytest and Lean 4.19.0 Std, run

```sh
bash research/anabasis014/check.sh
python -m pytest tests/test_anabasis014.py -q
```

For the optional 013 comparison pass the absolute path of its
[trusted source directory](https://github.com/DeepNeuron/open-recursion/tree/21feb07a8a5c37737f77e15bca035f06eed554dd/research/anabasis013)
as the script's only argument. The bridge verifies two file digests before
running the reader. The 012 simulator is on main.

[Foresight.lean](Foresight.lean) proves the monotone criterion, necessity of
extreme rows, unrestricted obstruction and coding criterion.
[Cancellation.lean](Cancellation.lean) proves soundness of XOR derivations
and the impossibility of dropping a pulse on a well-founded activation
order. [Certificates.lean](Certificates.lean) and [link.py](link.py)
recompute the three-slot reviewers and check all 537 selected subsets and
their optima, including the strict premium above. The general rank argument
is given in prose. Python supplies the panel, transfers, counts and codebook.
