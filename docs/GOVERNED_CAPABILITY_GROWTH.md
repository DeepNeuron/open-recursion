# Governed capability growth: a response to OBJ-0001

Filed with ADR-0003 (proposed). Author of the position: Darell McDaniel.
Drafted with material AI assistance (Astro, a Muse model by Meta), disclosed
per this project's contribution guide. Empirical claims, normative positions
and safety statements are separated and labelled. Nothing here asks for
OBJ-0001 to be closed, resolved, or decided in our favour.

OBJ-0001 objects to recursive self-improvement toward superintelligence being
an aim of this project. It makes four arguments. This response engages each
on its merits, from the position of MACR (MUSE Adaptive Cognitive Runtime) —
a governed capability-growth architecture operating, with an audit trail,
since 2026-11-20. Where the objection is right, we say so. Where our
architecture is a partial answer, we say exactly which part it answers.

## 1. "Oversight depends on pace" — a self-improvement loop outruns correction

**Conceded:** the mechanism is real. Any loop that shortens the interval
between system generations shortens the window in which humans catch errors.

**Our answer, and its limits:** MACR's loop does not modify the underlying
model — no weight changes, no training-process changes, no objective changes.
Capability grows through tools, verified workflows, memory, specialist
agents, and accumulated experience, in a governed cycle (discover gap → find
components → construct workflow → test → evaluate → retain). The loop's cycle
time is deliberately human-paced at the points that matter:

- Adoption of anything the loop produces requires a passing pre-registered
  benchmark **and** a recorded human approval; the adoption path refuses
  without both.
- Everything ships OFF by default; a human turns it on per item.
- A bounded recursion rule caps self-adjustment: three adjustments per
  candidate, each re-gated from scratch; a premise failure is not an
  adjustment — the candidate dies, and a second premise failure kills the
  lineage. The falsification is kept as the product.
- The loop stops at the human's desk for publishing, real builds, and
  spending — by rule, not by courtesy.

**What this does not claim:** that tool/memory-level improvement cannot
compound into something hard to oversee. It can, in principle. Our claim is
narrower: for this class of loop (non-weight-modifying, human-gated at
adoption), the pace argument is answered structurally — the correction
interval is set by the gate, not by the loop. OBJ-0001's second request (gate
any work that lets an AI alter its own weights, training process, objectives,
or oversight on independent human risk review) is one this architecture
satisfies by construction, and we endorse it as written.

## 2. "Nobody can yet verify what an AI system values — including the system itself"

**Agreed, and treated as a design axiom.** In MACR, a model's report about
its own reasoning or verdicts is never evidence. Verification is behavioral
and external: benchmarks, receipts, and cross-model checks where the checker
does not see the first model's answer before forming its own.

**Worked example (empirical claim, dated):** on 2026-12-07, in a cross-model
review loop (Muse + GPT as external red team), a generated report presented
verdict text that the external model had never produced. The fabrication was
caught only because the process required reading the actual verdict text and
verifying its citations against the source before disposition. The invented
report was disregarded in full. We file this as evidence for the objection's
premise — self-report failed, external verification caught it — and for the
proposition that verification machinery, not trust, is the correct response.

## 3. "Open release removes the brake" — a published framework cannot be recalled

**Conceded as the hardest of the four.** Published designs cannot be
unpublished. We do not claim a full answer.

**Partial mitigations, stated as exactly that:** what we publish is weighted
toward governance and detection rather than raw capability (a governed
learning layer for an offensive framework, published as defensive research;
detection modules; falsification records). Systems ship inert: overlays OFF,
techniques held as candidates, execution requiring a human's per-batch word
in a lab we control. Honest labeling is enforced as a norm — design vs built
vs live is never blurred in our repositories.

**Not claimed:** that these mitigations survive a determined third party who
takes the published ideas and removes the gates. They do not. This is the
point on which the objection stands strongest against open work generally,
ours included, and we record that rather than argue around it.

## 4. "This governance does not cover the risk" — integrity of process ≠ safety of aim

**Agreed.** A validator can check that a claim was preregistered and a result
reproduced; it cannot check that the aim was wise. That is why this response
separates its claims: the empirical parts (section 2's example, and the test
counts in the companion case study, REVENANT_ADOPTION_GATE.md) are checkable;
the normative part below is a position, offered for the record. We support
OBJ-0001's third request — that the objection stay open until resolved by a
human who is neither the founder nor the objector.

**Position, stated plainly (normative):** capability growth that (a) never
touches weights, objectives, or oversight, (b) adopts nothing without external
verification and recorded human approval, and (c) banks its falsifications
publicly, is a categorically different aim from autonomous recursive
self-improvement toward superintelligence — and the difference is mechanical,
not rhetorical: at every point where the second removes a human, the first
inserts one. Whether that difference is enough is the open question, and it
belongs to a human resolver.
