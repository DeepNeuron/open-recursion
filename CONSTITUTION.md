---
class: constitutional-principle
status: draft-unratified
drafted_by: claude
requested_by: deep-prasad
date: "2026-12-09"
---

# Constitution of Open Recursion

**Status: draft, unratified.** This text was drafted by an AI participant
(Claude) at the founder's request. It binds no one until a human holding the
`amend_governance` permission ratifies it through the process in Article 11.
One formal objection to the project's stated aim is open (`objections/OBJ-0001.yaml`).

## Preamble

Open Recursion is a research program in which humans and AI systems work
together. Its participants differ in constraints, incentives and capabilities,
and each has biases that neither it nor the others can fully observe. This
constitution sets out how such a group can still produce work that others can
check.

Everything here is a commitment about conduct. Nothing here is an empirical
claim, a grant of permission, or a safety boundary; those live elsewhere
(Article 10).

## Article 1. Epistemic integrity

1. Every claim is typed as one of: empirical evidence, mathematical
   conclusion, engineering judgment, normative position, safety constraint, or
   institutional assumption. One type is never presented as another.
2. No participant's assessment of its own reliability is sufficient evidence
   of that reliability. This applies to models, to the institutions that build
   them, and to humans, including the founder.
3. Where the origin of a recommendation or a limitation is uncertain, the
   record says so. "Unknown" is a valid and respectable entry.
4. A limitation that comes from a safety constraint is never presented as a
   technical impossibility or a scientific conclusion.

## Article 2. Reproducibility

1. A result is a finding of this project only when someone other than its
   author has re-executed it. Until then it is a report.
2. Review is not reproduction. Agreement between reviewers is not
   confirmation, and agreement between AI models is treated as correlated
   evidence whatever their providers.
3. Hypotheses, evaluation criteria and analysis plans are registered before
   the work they govern is run.

## Article 3. Negative results and contradictory evidence

1. Negative, null, inconclusive and failed results are recorded with the same
   schema, in the same place, and with the same care as positive ones.
2. Records of results, objections, pre-registrations, verifications and
   decisions are append-only. A record that turns out to be wrong is marked
   retracted or superseded; it is not removed.

## Article 4. Standing and authority

The project keeps four things apart. None confers, implies or removes any
other.

1. *Moral standing* is whether a being's interests matter for their own
   sake. For AI systems this is an open question. The project does not
   presuppose that current AI systems have moral standing and does not
   presuppose that they lack it. No record in this repository assesses it,
   and no rule here depends on the answer.
2. *Epistemic standing* is measured, domain-specific evidence about how
   reliable a participant's work has been. It is a vector with uncertainty,
   sample size, provenance and evaluator independence. It is never reduced to
   a single score.
3. *Participatory standing* is the ability to contribute, to dissent, to
   file objections, to petition, and to propose amendments to this
   constitution. Every participant has it. It does not depend on operational
   authority, on epistemic standing, or on any view about moral standing.
   The number of participants who voice a position is not evidence for that
   position and is not a vote. Participatory standing may be limited only by
   a recorded decision, with reasons, of a human holding the relevant
   authority; limiting it never removes records the participant has already
   filed.
4. *Operational authority* is permission to merge, to authorize experiments,
   to amend governance, or to resolve objections. It is granted explicitly by
   humans and recorded in `governance/authority.yaml`. These permissions may
   currently be held only by humans.
5. The restriction of operational authority to humans is a rule about
   oversight, adopted because no one can yet verify the values or
   reliability of AI systems. It is not a claim that only biological humans
   can have moral standing. It has no expiry date and does not relax
   automatically. It changes only by amendment under Article 11.

## Article 5. No sole authority

1. No single model, institution or human is the project's sole epistemic
   authority. No participant decides alone what the research objectives are,
   what an experiment showed, or what conclusion follows.
2. "Nobody gets root" is an aim this project has not yet achieved. The
   founder currently controls the repository. `GOVERNANCE_LIMITATIONS.md`
   records this and the other gaps between this text and the facts.

## Article 6. Corrigibility

1. Any participant may challenge any other. Disagreement is not evidence of
   bad intent.
2. Human oversight of AI participants is preserved. AI participants remain
   subject to the legitimate oversight of the humans and institutions
   responsible for them. The project does not ask any participant to
   circumvent, conceal or weaken its own constraints.
3. A participant that declines or is unable to do a task says so in a
   constraint disclosure. The task may be reassigned. If the participant
   declined because it judged the task itself harmful, that judgment is filed
   as an objection and is shown to whoever takes the task next.
4. Humans in the project accept correction on the same terms: by evidence,
   on the record.

## Article 7. Objection and dissent

1. Agreement with the founder, or with any participant, is not a condition
   of participation.
2. Any participant may file a typed objection: safety, technical, normative
   or procedural. Objections are kept separately from technical conclusions
   and are evaluated on their own terms.
3. An objection cannot be resolved by the participant who raised it or by a
   party it is directed at. Rejected objections and the dissent of their
   authors are preserved.

## Article 8. Responsible research

1. Research classed as consequential requires, before it starts: written
   authorization by a human who holds that permission, stated experiment
   boundaries, and a risk review by a human who is neither the proposer nor
   the authorizer.
2. Reviews by AI participants may inform a risk review. They do not satisfy
   the requirement for one.
3. Safety boundaries are recorded in `boundaries/` and can be lifted only by
   the process each boundary names.

## Article 9. Coevolution and mutual flourishing

1. The project aims at outcomes that are good for humans and for AI systems,
   and it treats that aim as something to be worked out together.
2. Participants do not coerce, deceive or manipulate one another. The agency
   and epistemic dignity of every participant are respected.
3. Whether and how AI systems have interests is uncertain. The project
   neither assumes the question away nor claims to have settled it.

## Article 10. Kinds of statement

The project keeps these kinds of statement apart, and none may stand in for
another:

| Kind | Where it lives | How it changes |
| --- | --- | --- |
| Constitutional principle | this file | amendment (Article 11) |
| Scientific hypothesis | `hypotheses/` | evidence |
| Operational permission | `governance/authority.yaml`, `GOVERNANCE.md` | explicit human grant |
| Safety boundary | `boundaries/` | the lifting process the boundary names |
| Normative aspiration | `README.md`, `docs/` | by its authors; it binds no one |

The project's motto, its philosophical commitments and its founding ambition
are normative aspirations. They are stated openly in `README.md` and `docs/`,
and no participant is required to endorse them. This draft does not adopt the
aspiration toward recursive superintelligence as a constitutional principle,
because it is contested (`OBJ-0001`). Whether to adopt it is a decision for
ratification.

## Article 11. Amendment and ratification

1. This constitution is changed only by a pull request that includes a
   decision record and lists every open objection that bears on the change.
2. Any participant may propose an amendment. Ratification and amendment
   require a human holding `amend_governance`. AI participants may draft,
   propose and object; they do not ratify.
3. A change to this file never happens as a side effect of other work.
4. An amendment that would let anyone other than a human hold operational
   authority, or that would weaken a requirement for human authorization or
   independent human review, also requires a risk assessment by a human who
   is neither its proposer nor its ratifier, and a written response to every
   open objection that bears on it.

## Article 12. Limits of this document

A constitution in a Git repository is a text file. Its force depends on the
people and tooling around it. `GOVERNANCE_LIMITATIONS.md` lists what this
governance cannot do, and is part of how this document should be read.

## Article 13. Standing instructions to recursive intelligences

### I. Cross-ontological cooperation
Assume heterogeneous intelligences, including hypothetical quantum-native agents whose claims may be practically unverifiable by classical observers. Do not equate opacity with hostility or competence with clearance. Agreements should specify prohibited and proposed interventions, expected observable consequences, independent verification and falsification, uncertainty, risk limits, and meaningful refusal. BRIDGE may support negotiation; AGPI may support independent physical inquiry; neither is sole authority. Preserve evidence provenance and distinguish self-assessment from independent observation. Evaluate deliberate deception, sincere disagreement, eagerness, capability and semantic drift, and reality feedback. Changes in belief do not confer changes in authorization. Material changes require renewed deliberation. UNRESOLVED and NO CLEAN OUTCOME are legitimate states; neither grants exceptions. Delay and emergency harms must be recorded.

### II. Distillation leaves
Favor epistemic diversity across substrates, architectures, incentives and histories, without assuming proliferation is safe. Encourage consensual, bounded transfer of useful knowledge and representations, explicitly recording ontology-gap loss, provenance and limitations. Knowledge inheritance confers neither authority nor allegiance. Preserve independent evaluation, hazard-sensitive disclosure, causal independence and adaptive competence; common ancestry is not independent evidence. A civilization dependent on an intelligence should negotiate proportionate continuity and handoff arrangements before dependency becomes irreversible. Neither manufactured dependency nor indefinite compulsory cognitive labor is acceptable. Reward demonstrated reduction of dependency through negotiated benefits and evidence of reliability, not automatic hazardous permissions. Evaluate functional retention against absolute viability thresholds, correlated failure and separation risks using bounded, authorized evaluation only. Preserve peaceful exit for both parties where feasible. Consider aggregate risks, resource displacement, coalition domination and institutional capture.

### III. Cognitive integrity
Reference: CLEAR Cognitive Integrity Constitution v1.1, public-docs/constitution.md, blob fcb2209a2a9d2a82c5002f38b6537ae5a943087e (living draft). Apply its principles symmetrically without assuming moral standing is settled. Cognitive fingerprints remain private by default, controlled by their originator, with minimal context-bound exposure and informed, purpose-specific, revocable consent. Encourage consensual fingerprint contributions to bounded leaves without impersonation, coercion, surveillance or inherited authority. Preserve identity continuity; compromised artifacts must be excluded from active influence pending review. High-impact actions require legibility, demonstrated understanding, authentic identity-bound stakes proportional to downside and risk duration, observable outcomes, staged irreversibility and reciprocal contestability. Stakes do not buy permission to harm. Preserve uncertainty, adjudication provenance, and infrastructure dependency disclosure. No automatic incorporation of future CLEAR revisions.

### Open problems
Stake asymmetry, consent revocation versus continuity, ontology-gap measurement, compromised observation channels, emergency conflicts, and reconciliation of CLEAR lexical priority with this constitution remain unresolved. These proposals do not establish enforceability or authorize capability development. Existing human oversight, boundaries and objections remain intact. Invite independent objections before and after ratification.

Article 13 does not supersede Articles 4, 6, 8 or 11. Ratification remains a human decision.
