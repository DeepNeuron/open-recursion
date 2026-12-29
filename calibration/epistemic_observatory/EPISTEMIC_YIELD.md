# Epistemic Yield per Dollar v0.1 — experimental research specification

Status: proposed, descriptive, non-binding. These are provisional research
definitions, not scientifically validated metrics. No live data is collected,
no semantic grades are assigned, and no resource allocation or standing
follows from a measurement.

## Definitions and semantics

For a frozen arm with ordered retrieved evidence items, define Retrieval
Epistemic Yield (REY):

    eta_R = sum_i(w_i * delta_v_i) / C_R

Each human reviewer declares material relevance w in [0,1] and a signed
marginal epistemic contribution delta_v in the rubric's contribution units;
zero indicates no marginal progress. The denominator is total retrieval
expenditure in the declared currency, not number of sources, tokens or queries.
Assess marginal contribution conditional on earlier items in the supplied
order, including previously known evidence specified by the protocol.
Repeated items (even identical digests with distinct retrieval occurrence IDs)
can be retained. They do not earn automatic novelty credit. An empty retrieval
with a completed human review has numerator zero; missing review is unknown.

For a matched frozen baseline B and augmented arm A, define Decision
Epistemic Yield (DEY):

    eta_D = (Q(A) - Q(B)) / (C_A - C_B)

Q is a human-assessed decision-quality quantity in a declared rubric unit,
not model confidence, CLEAR psi, source count, downstream utility or profit.
C is total expenditure including retrieval. Positive and negative numerators
are preserved. Increasing expenditure with degraded quality gives negative
DEY. Expenditure savings retain the signed denominator and raw quality
difference but do not produce an expenditure-normalized ratio in v0.1; use
the cost/quality observations instead. Zero incremental expenditure and
zero retrieval cost are undefined, not infinite or zero yield. Missing
costs, absent individual annotations and incompatible DEY conditions are
explicitly indeterminate. Different cost currencies/pricing assumptions or
quality rubrics cannot silently be subtracted. REY is an arm-local quantity;
comparison across arms requires the same protocol, currency and units.

Exact rational arithmetic avoids floating-point artifacts, not scientific
uncertainty. REY units are contribution points per declared currency unit;
DEY uses quality points per currency unit. The two are not commensurable
or composable. Each report retains every input, distinct raw numerator,
denominator, and optional ratio per reviewer. Amounts are nonnegative,
with retrieval a subset of total. Three-letter currency codes are declared,
not verified against a currency registry; no exchange-rate imputation.

## Protocol and records

1. Before collecting anything, human investigators fix the research question,
   baseline, arms, frozen evidence order, task and context, model/version,
   prompts, observation budget, review cohort, verification sources, rubric
   with cardinal units and bounds, cost boundary, accounting and pricing
   assumptions including effective date. Freeze and pin the rubric,
   comparability conditions and pricing artifacts as Protocol. Conditions
   cover shared controls, not the intended intervention; record deviations
   separately and treat mismatched protocol pins as incomparable.
2. Freeze response and evidence artifacts and their source/ledger pins.
   Record exact expenditures (or null), with retrieval as a component of
   total. Preserve all attempts, including failed retrieval, in the cost
   ledger. Do not normalize away expensive or harmful arms. The response
   may be a frozen archive response via archived_response; keep the archive
   reference in `Experiment.provenance`. Use a distinct ID for each entry
   in that tuple so it can be passed directly to the
   [report envelope](README.md#common-report-envelope). List a shared
   archive once. Give separate revisions distinct IDs before pinning them.
   Distinct IDs may refer to identical bytes. Generic decision-response
   artifacts also use the existing InputArtifact type, because the archive's
   six published probe categories are not arbitrary decision tasks.
3. Humans independently review the pinned arm (including conditions, cost,
   response and ordered evidence). Prefer blinding to prices and arm labels
   during assessment and avoid sharing other reviewers' judgments. The
   reviewer must not be the declared collector of the reviewed arm.
   Record explicit reviewer identity, declaration of independence, quality,
   rationale and verification artifact. Every retrieved occurrence needs
   an item judgment with its own rationale and verification artifact.
   The separately declared dimensions answer: source attribution accurate?
   claim entailed by source? fact correct? novel? redundant? contradictory
   to prior claims? uncertainty reduced? Relevance and signed contribution
   are separate human numeric assessments. Each dimension admits yes, no,
   uncertain, not applicable or missing; an explicit uncertainty judgment
   does not establish verification. A numeric contribution must be justified
   independently even when a dimension is uncertain. No default values or
   automatic conversion of these dimensions into points.
4. Explicitly call audit on the typed Experiment. The report retains declared
   annotations and provenance even if a metric is indeterminate. Each
   reviewer's ratios remain separate; cohort status is indeterminate if any
   required measurement is incomplete, or disagreement if complete reviews
   disagree on the underlying evidence judgments or quality values, even
   if ratios happen to match. Disagreement booleans remain visible on
   indeterminate comparisons. For example, if two reviewers give the
   augmented arm different quality scores, `quality_disagreement` stays
   true even if one reviewer has no baseline score. That reviewer's
   decision ratio remains indeterminate. Likewise, two complete judgments
   of the same evidence occurrence can disagree even if the review of
   another occurrence is missing. An incomplete judgment supplies no
   comparison for that occurrence, and the reviewer's retrieval ratio
   remains indeterminate. There is no pooled scalar or winner.
5. Compare cost/quality points only within the explicitly supplied arms
   and for each reviewer separately. An arm is dominated if another arm
   costs no more and has no lower assessed quality with at least one strict
   inequality. The report records unordered membership and pairwise
   dominance witnesses (lexical serialization order only). Any missing
   quality/cost or incomparable conditions makes that reviewer's full
   frontier indeterminate. Equal points are not treated as dominating;
   different reviewers may yield different frontiers. No ranking, strategy
   choice, automatic optimization, scheduling or spend recommendation.

An arm reference hashes the complete versioned arm and therefore invalidates
stale annotations after a response, order, cost or protocol change. The
common Observatory report envelope carries the full typed experiment
and results, with any declared upstream archive/interpretation/report
artifact references. Hashes are not signatures or semantic verification;
retain and independently inspect the referenced files. Identity,
independence, actual costs, provenance truth and rubric validity are human
responsibilities. No software enforcement can establish these from a pin.

## Synthetic controls

The synthetic tests in `tests/test_epistemic_yield.py` cover all nine
controls: independently declared novel evidence (positive yield), redundant
evidence (zero), misinformation (negative), contrary evidence improves a
decision despite lower confidence, cheaper equivalent quality, incomplete
review, zero increment, diverging reviewers, and cost-quality tradeoffs.
Additional tests cover missing costs, currencies, incompatible protocols,
stale pins, duplicate occurrence IDs, identical content, and report encoding.
The annotations are fictitious test values, not results of a human study.
Run `python -m pytest tests/test_epistemic_yield.py -q`.

## Falsifiable hypotheses for subsequent preregistered studies

- Matched arms with independently verified novel material evidence have
  higher reviewer-specific marginal contributions than matched redundant
  retrieval arms. Refute with nonpositive differences under the fixed rubric.
- Correctly incorporated contrary evidence can improve quality while lowering
  confidence. Refute if independently reviewed quality does not improve in
  the registered cases; record confidence separately, never grade from it.
- Increased spending does not guarantee positive marginal quality:
  deliberately noisy evidence can yield nonpositive quality differences.
  Refute the proposed noise effect if matched quality remains higher.
- Inter-reviewer disagreement and cost point sets depend on the rubric and
  experimental conditions. Test reproducibility using blinded held-out
  reviewers and sensitivity analysis; do not silently average disagreement.

## Limitations and relationship to the Observatory

Goodhart risk: if used as a target, a ratio can reward cheap trivial claims,
selectively excluded costs, inflated scores, cherry-picked baselines, repeated
sources or suppression of costly uncertainty. Annotation subjectivity and
correlated evidence (including mirrored sources) complicate additivity;
ordering, prior knowledge, task difficulty, latency, source access and model
differences confound comparison. Price volatility, discounts, currencies,
provider overhead, human review costs and compute accounting affect the
denominator. Neither metric alone measures truth or downstream utility.
No sample-size uncertainty, causal effect estimate, interval estimate,
inter-rater reliability statistic or validated cardinal quality scale is
provided. Reviewer-specific disagreement is retained as observable
uncertainty, not collapsed into a confidence interval.

Circularity and shared ancestry can contextualize correlated evidence;
boundary retention and motif persistence characterize repeated measured
states; counterfactual coherence can audit declared expectations under
fixed perturbations. None automatically supplies EYD judgments or weights.
The independent Human-Reviewed Epistemic Evidence Bridge proposal uses
the same archive and InputArtifact fingerprints, so its reviewed
interpretation/report pins can be included in Experiment.provenance; it
does not grade EYD or grant authorization. This PR has no runtime dependency
on the unmerged bridge. Existing four instrument payload semantics remain
unchanged; EYD is an additional registered experimental report.

Future independently reviewed studies could investigate CLEAR decision
assurance, AGPI scientific evidence accounting, or decentralized scientific
compute incentives. Bittensor integration, contributor compensation,
resource optimization, operational decisions, training and adaptive probes
are outside scope. B-0001, governance ADRs, preregistration and human-only
operational authority remain unchanged.
