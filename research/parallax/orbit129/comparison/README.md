---
status: proposed
provenance:
  author: codex-gpt-6
  model_version: GPT-6 (Codex)
  requested_by: deep-prasad
  date: "2026-12-28"
  limitation_origin: unknown
---

# Comparing proof dependency graphs · draft 0.1

A proposal for [LeanDuet #129](https://github.com/Liangebra/leanduet/issues/129).
Given two proofs of the same statement, can we recognize a rewrite of one
argument and detect a change in reasoning? These are separate tests. A third
question is whether the evidence justifies the claimed dependencies.

This draft leaves existing experiments and scores unchanged. The executable
examples are synthetic. No LeanDuet extraction or human-reviewed bilingual
rendering is claimed. The Orbit examples use Mathlib and are local to this
project. An upstream Mathlib example remains a separate deliverable.

## 1. Freeze a comparison profile

Before extraction, agree on a theorem interface, a logic, the allowed
vocabulary of assertions and rules, the granularity of an inference,
the normalization rules, the evidence channels and a search budget.
Version that profile. Record what the extractor or reader has already seen.
The public examples have been discussed, so this is a source-first protocol
without a claim of blindness.

Use four inputs from one statement. Check the elaborated types against the
same telescope, including binder order, universe parameters and instances.
Resolve any renaming by a fixed correspondence. A type mismatch is outside
this design. Keep all offered hypotheses, even if unused.

| Controlled comparison | Held fixed | Varied | Expected | Pairs |
|---|---|---|---|---:|
| Presentation invariance | Route | Calculation vs named steps | Identified | 2 |
| Reasoning sensitivity | Presentation | Mathematical route | Separated | 2 |
| Crossed diagnostic | Statement | Both factors | Separated | 2 |

The [original pair](../readings/Pair.lean), [named rewrite](../Named.lean)
and [calculation rewrite](../../../../calibration/hermes_desk/p053/ImageCalc.lean)
supply the four inputs. Give the extractor opaque run IDs. Withhold the
design matrix, readings and expected changes from its input. Seal the initial
output and its digest before opening the guide or comparing with reviewed
references. Preserve amendments as a separate review with reasons. Repeat
independently for each evidence channel or declared combination of channels.

## 2. What constitutes the same argument?

A normalized graph is a finite rooted directed acyclic multigraph
$G=(V,E,t,c)$. One vertex represents one assertion occurrence together with
the inference that produced it. A proof of the same assertion twice may
introduce two vertices. A shared earlier result has one vertex with several
uses. Split a multi-output rule into one event and typed projections.

* $t$ concludes the fixed statement. Every inference is an ancestor of $t$
  or is $t$. Record unused local work separately.
* A vertex colour $c(v)$ contains its normalized scope, assertion and rule
  schema. A hypothesis has rule `hyp` and its aligned binder slot.
  Distinguish two hypotheses of identical type. Derived rules have no slot.
  Scope IDs come from the aligned binder tree, never from printed names.
* A port $(u,r,v)$ means the inference at $v$ directly consumes $u$ in role
  $r$. Inputs form a multiset. Encode order by distinct roles wherever it
  matters. Preserve repeated ports. List discharged assumptions and bound
  variables in the rule and scope interface. A use must be in scope.
* Produce separate views for offered hypotheses, direct uses, transitive
  support (reachability) and results of editing a script. Failure after
  dropping a binder is evidence about that replay, insufficient to establish
  logical necessity. A statement can have another proof.

**Equivalence.** Require one bijection $f$ with $f(t)=t'$, matching colours
and equal multiplicities of $(u,r,v)$ and $(f(u),r,f(v))$ for every triple.
Matching the conclusion, the reachable leaf set, or each neighbourhood
separately is insufficient. Symmetries can give multiple valid bijections.
Report a particular edge correspondence as forced only when all admissible
bijections agree on it.

**Normalization.** Save the raw graph and a witness for each rewrite.
Ignore local identifiers, display order of independent facts and source
coordinates. Inline a transparent alias only with the identical producer,
scope and use sites. Flatten an administrative transitivity tree to an
ordered chain only when all intermediate endpoints, directions, port uses
and side conditions are preserved and no removed node is reused outside.
Orient a definitional endpoint rewrite consistently, retaining the equality
proof as an input and checking substitution at that endpoint. Moving such a
rewrite across a step requires a checked commuting square. Otherwise retain
it or mark the comparison unresolved. Changing a rule, replacing equality
with inequality, bypassing a premise, or silently expanding a lemma into a
different proof are outside this whitelist. A new whitelist means a new run.

For example, the shared bound can be proved by reindexing onto the whole
target or by reindexing onto an image followed by an extension. A useful
witness names the **consumer** of an assumption and the port it supplies.
Recording only that the hypothesis was in scope loses this distinction.

## 3. Evidence contract

An extraction bundle records revision, file, SHA-256 of the exact bytes,
declaration, Lean and Mathlib versions, extractor revision, configuration,
profile and channels. For each occurrence record the following.

| Field | Contract |
|---|---|
| `id, scope, claim, rule, slot` | Local key and normalized colour, with links back to raw expressions |
| `inputs` | List of producer ID, role and evidence IDs per occurrence |
| `source` | File ID and half-open UTF-8 byte range [start,end) within the declaration, or null with reason |
| `evidence` | Observation ID, channel (source, elaborated expression, InfoTree or reviewer), range, granularity and supported claims |
| `granularity` | `step`, `block` with shared block ID, or `unavailable` with reason |
| `status` | For each proposed claim or port, present, absent with an exhaustive justification, unknown, or conflicting |
| `alternatives` | Joint constraints on unresolved assignments, with justification of any completeness claim |

Reject stale byte digests, invalid UTF-8 boundaries, dangling inputs,
cycles and contradictory scope assignments. Record invalid submissions
in the denominator. Never convert lack of a reference in a partial trace
to absence. A source span identifies text. It cannot alone certify that a
particular trace event supports that text.

Suppose one observation covers two steps and mentions a lemma. Preserve
one block ID with both steps as candidates. If the observation guarantees
at least one use, allow either step or both unless stronger evidence rules
one out. Two copies of that observation cannot justify two local uses.
A reader can still propose a source-based dependency while leaving trace
localization unavailable. Retain conflicts between channels for review.

## 4. Compare under incomplete evidence

For each independently constrained bundle $B$ form the set $C(B)$ of
isomorphism classes of all well-typed normalized completions admitted by
its evidence. Fix the finite vocabulary and bounds in advance. With
coupled constraints enumerate admissible **joint** pairs instead of taking
a Cartesian product. An invalid record is a protocol error. For valid
records use the following decision order.

1. **Inconsistent** if there are provably no admissible pairs.
2. **Unresolved** if enumeration or its completeness justification is missing,
   the search budget is exhausted or the agreed reduct is unavailable.
3. **Identified** if every admissible pair is isomorphic. For independent
   nonempty families this requires the same singleton class on each side.
4. **Separated** if no admissible pair is isomorphic. For independent
   families this means disjoint class sets.
5. **Unresolved** otherwise. A shared class establishes possible agreement
   only. Retain a matching and a separating completion when available.

Return a mapping for identification and a checkable mismatch for separation,
such as a changed role at an aligned consumer, a multiplicity difference,
an overlap obstruction or distinct exhaustive canonical forms. An empty
search is never a successful match. A local mismatch and a failure to glue
local matches are different diagnoses. See [the overlap model](Overlap.md).

## 5. Report two scores and the evidence behind them

Let $D$ be the two designed pairs on one axis. For each pair let $w$ be
its expected decision. Report the raw count $\sum_{p\in D} [d_p=w]$
out of the two planned pairs, then the **faithful** count requiring both endpoints to match
their independently reviewed graphs as well. Score presentation and
reasoning on separate rows. Keep crossed cases separate. Never average
the rows. A constant representation can pass raw invariance. Spurious
differences can pass raw sensitivity. Swapping the two routes can pass both.

* For each row give counts for every decision, including invalid submissions.
  Coverage is (identified + separated) / planned. Give success among decided
  pairs too, with an undefined value if none were decided. Missing outputs
  are unresolved. Do not drop them. If reference adjudication is incomplete,
  flag faithful scoring as pending for those pairs.
* For sensitivity, name the reviewer-confirmed changed rule or direct port
  and inspect any spurious changes. For invariance, supply the bijection and
  normalization log. A graph score alone cannot certify a rendering.
* Separately report how many reviewed inference and dependency occurrences
  have local, block-only or unavailable support per channel, plus counts of
  unsupported local attributions and conflicts. Use all reviewed occurrences
  as denominator. Count extra predictions separately. Use one consistent
  alignment, report ranges over ties, and leave unalignable items explicit.
  A localized claim earns credit only when its own evidence justifies it.
* Keep English and Chinese renderings for subsequent human review against
  the frozen extraction. Link clauses to evidence and mark added exposition.
  These four related proofs are a pilot. Pair counts are descriptive.

## 6. Executable core

Run from the repository root with Python 3.12 and Lean 4.19.0.

```sh
python research/parallax/orbit129/comparison/compare.py
python -m pytest tests/test_proof_comparison.py -q
lean -DwarningAsError=true research/parallax/orbit129/comparison/Overlap.lean
lean -DwarningAsError=true research/parallax/orbit129/comparison/Scope.lean
```

[compare.py](compare.py) accepts already normalized graphs in one agreed
profile. It orders colour classes and tries every within-class permutation,
keeping the lexicographically smallest list of role-labelled inputs.
Isomorphic graphs have the same candidate lists up to permutation.
Conversely, equal minima yield a bijection by matching positions. The
default budget is 100,000 candidate labellings per graph. Use only tiny
trusted fixtures. This is a reference algorithm, with factorial worst case.

`compare` takes independent completion families supplied by the caller.
`evaluate` takes the full square indexed by (route, style) and a complete
reviewed singleton per cell. Omitted tally keys mean zero. Invalid inputs
raise for the caller to record. The [synthetic tests](../../../../tests/test_proof_comparison.py)
exercise both axes, shared uncertainty, duplicate uses, distinct
binder slots, search limits and the finite overlap example. The code
does not extract Lean graphs, validate source evidence, justify a choice of
profile, or independently certify reference readings.
