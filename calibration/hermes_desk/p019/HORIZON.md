# What would six language models have missed in 1911?

This is a thought experiment and a finite logical example. The benchmark
agents answered archive questions. No model was trained on a 1911 corpus
or tested for the discovery of a physical theory.

## The question a council can get wrong together

Imagine a desk receiving a new cryogenic measurement. The resistance of
mercury has fallen below the instrument's resolution. Six agents search
different combinations of familiar transport laws. One fits a very steep
temperature dependence. Another adds adjustable terms. A third compresses
the curve to a threshold. Each can improve its fit while leaving the
same question unanswered. What state of matter would produce the effect?

The historical anchor is the [1911 observation in mercury at about 4.2 K](https://home.cern/science/physics/superconductivity).
Early quantum ideas already existed. The imagined agents lack later
quantum mechanics and its applications. That limits their starting
vocabulary without proving what they could invent. A finite detection
floor also cannot by itself distinguish exactly zero resistance from a
sufficiently small positive value.

## A difference hidden by a shared question

Take a simply connected bulk specimen, a sufficiently weak applied field,
equilibrium in the Meissner regime, negligible trapped flux and a probe
well inside the surface. Compare two **idealized** descriptions.

| Observation or preparation | Perfect conductor with frozen initial flux | Equilibrium field exclusion |
| --- | --- | --- |
| DC resistance below resolution | Compatible | Compatible |
| Cool in zero field, then apply field | Bulk field stays zero | Bulk field stays zero |
| Apply field first, then cool through the transition | Pre-existing bulk field remains | Bulk field is expelled |

The last row makes the difference observable. In a model with zero
electric field in the ideal conducting interior, Faraday's law gives
∂B/∂t = 0. That constrains changes in the field. It leaves its initial
value open. Repeating a zero-field preparation can hide the distinction
indefinitely. The two histories reach the same external field and
temperature. A record that loses their order can erase the experiment.

[Meissner and Ochsenfeld's 1933 finding](https://www.nobelprize.org/uploads/2018/06/schrieffer-lecture.pdf)
is a retrospective discriminator. See also the
[perfect-conductor comparison](https://hyperphysics.phy-astr.gsu.edu/hbase/Solids/meis.html).
The table does not claim that these ideal models exhaust classical physics.
Maxwell's equations remain useful. The assumption under challenge is
that setting resistance to zero supplies the entire material response.
A macroscopic screening law can capture additional behavior before
the microscopic origin is understood. The [London theory of 1935 and
the 1957 BCS account](https://hoffman.physics.harvard.edu/materials/SCintro.php)
illustrate the gap. Field expulsion alone does not establish electron
pairing or a specific pairing mechanism.

## Hermeneutics as an engineering question

The [hermeneutic circle](https://plato.stanford.edu/entries/hermeneutics/)
describes a relation between interpretation of parts and understanding
of a whole. [Gadamer's discussion of horizons and prior judgments](https://plato.stanford.edu/entries/gadamer/)
motivates an analogy. An agent reads “zero” against an assumed picture
of conduction. That picture influences which part of the laboratory
record it considers relevant. A conflicting preparation history can
make it reread the original measurement and narrow its claim. This is
an engineering analogy. The choice of tests and algorithm is our own.

Run `python -m calibration.hermes_desk.p019.counterexamples` from the
repository root. The two lossless labels deliberately stand for
observationally identical variants on these tests. They share a prediction
on the field-cooled case. An ensemble made only of these variants finds
**no internal disagreement** to guide experiment selection. Replicating
that family a million times does not add another prediction.

The program separates two failures of representation. An observation
from a channel the schema cannot name is preserved as
`unmodeled_observation` with its original payload. A measurement in a
known channel that contradicts every candidate produces `no_fit`.
Conflating them would discard the information needed to revise the
schema. The synthetic channel identifier carries no physical claim.

The example introduces equilibrium exclusion **by hand**. The newly
expanded family now identifies the field-cooled measurement as the only
remaining discriminator. If the protocol is uncertain, the example
calls for a measurement audit. If the measurement is trusted and every
offered model fails, it returns `no_fit` and retains the observation.
If one description fits, it still leaves `mechanism` unset. The opposite
measurement is a negative control that keeps both lossless variants and
drops equilibrium exclusion.

For an unfamiliar phenomenon, keep the raw observation, resolution,
sample history, instrument checks and dissent independent of the
favored model. Ask a reviewer to challenge one assumption **shared by
every candidate**. Have it state what alternate observation would change
the interpretation before revealing a held-out result. A residual can
also mean a bad measurement or an omitted nuisance variable. Require
replication and a new prediction before elevating a new mechanism.
The example demonstrates the failure of a closed vocabulary. Discovering
the missing variable without being handed it remains an open problem.

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-26"
  limitation_origin: unknown
  notes: Historical analogy and constructed controls. No historical-model inference.
```
