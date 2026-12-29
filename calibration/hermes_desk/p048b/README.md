# PARALLAX-048B · Ontological Translation and Conceptual Conservation

[Results](../../../results/RES-5748.yaml) · [Hypothesis](../../../hypotheses/H-5748.yaml) · [Plan](../../../prereg/PRE-5748.yaml) · [Prompts](protocol.py) · [Scoring](score.py) · [Lean](Transfer.lean)

Can an agent preserve what causes an outcome, what would happen under
an intervention and which evidence would falsify a rule when one object
becomes a group and an outcome changes polarity? This companion to
[048](../p048/README.md) follows the [047 teach-back](../p047/teachback/README.md)
question. It tests a supplied mapping. Discovering a new ontology or
teaching an analogy requires a different experiment.

## Findings

[Aggregates](pooled.json) · [Hosted run](https://github.com/DeepNeuron/open-recursion/actions/runs/52203780593) · [Frozen collector](https://github.com/DeepNeuron/open-recursion/blob/255e3383da72c6bd5559ce7e5fe4a8b9b52fea2c/.github/workflows/parallax-048b-inference.yml)

**0 of 48 blocks passed.** The panel solved 0/24 when
the counterfactual distinguished the two circuits and 0/24 when
the separate test did. This refutes the registered conjunction on this
panel. All columns below count correct answers out of 96 except the
last column, which requires both mechanisms out of 48 pairs.

| Setting | Direct cause | Counterfactual | Falsification | Exact triple | Both twins |
|---|---:|---:|---:|---:|---:|
| Circuit | 47 | 45 | 48 | 12 | 0 |
| Water | 47 | 47 | 49 | 12 | 0 |
| Archive | 48 | 48 | 51 | 14 | 0 |

None of the 96 mechanism cases yielded matching decoded answers
across all three settings. The run used 288 requests
and 45,184 prompt and completion tokens.

**Only one of 144 pairs got the direct cause right for both twins.**
This additional diagnostic follows from the released counts. The
parent answer stayed fixed on 140 pairs, earning one hit per pair.
It changed on four. There were 142 parent hits in total, leaving two
hits on those four pairs. Each changed pair is either right twice or
wrong twice. One was right twice (circuit) and three were wrong twice.

This gives a simpler explanation for the zero complete blocks. The
agents struggled to track the wiring even in the source circuit.
The panel cannot isolate a translation-specific deficit from failure
to answer the source task, parse the labels or use the response format.
The vocabulary, number of parts and output polarity vary together.

| Setting | Coherent with selected parent /96 | Both twins reversed /48 | Parent answer changed /48 |
|---|---:|---:|---:|
| Circuit | 24 | 0 | 3 |
| Water | 24 | 0 | 1 |
| Archive | 27 | 0 | 0 |

A reversed pair gives each circuit the other circuit's full answer.
Changing the parent bit between twins is necessary but insufficient.
The two roles on each model share weights. We make no population claim.

## A matched problem

A switch normally sets a relay. In one circuit the lamp copies the
switch directly. In its twin the lamp copies the relay. Watching the
lamp during normal operation cannot distinguish these circuits.

| Representation | Upstream input | Effective relay | Outcome when lamp is 1 |
|---|---|---|---|
| Circuit | Switch | Relay | Lamp on |
| Water system | Demand | Either valve open | Flow on |
| Archive | Request | Both approvals present | Blocked flag off |

Take an active request. Force approvals to (1, 0). The effective relay
is now off. The direct twin remains unblocked. The mediated twin is
blocked. In a separate trial set request to 0, force approvals to
(0, 1), and observe blocked = 1. Both twins permit this observation.
Observing blocked = 0 in that trial would contradict **both**.

Each role answers three questions together in a fresh context.

1. Does the output depend directly on the upstream input or the group?
2. Holding that input fixed, what is the output after forcing the group members?
3. In a separate forced trial, does the observed output contradict the specified mechanism?

We vary the factual input, effective forced value and observed source bit
over all eight combinations. The second trial reverses the input and
swaps member order, keeping the effective forced value. Thus exactly
one trial distinguishes the twins. Both the observation and prediction
must be recoded in the archive. The truth of a contradiction is unchanged.

## What counts

Six roles share three frozen models. Each sees both twins across all
three settings for each combination. We require all 18 decisions in
a block. More than 12 of 24 blocks must pass in **each** stratum,
depending on which trial distinguishes the twins.

A legal triple occurs twice per eight inputs for a fixed mechanism.
A policy giving only two distinct answers for that mechanism can
therefore clear at most four of eight blocks. This is a global bound.
A higher score could still come from a shortcut using more information.

Self-consistency checks whether a response agrees with its own chosen
parent. Cross-setting consistency checks whether the three decoded
answers agree. A role can be perfectly consistent on the wrong graph.
Only exact agreement with the intervention model earns primary credit.

Lean proves that interventions with the same effective value agree,
that the target prediction and source prediction commute with recoding,
and that a falsifying observation remains falsifying. The collector
checks all 29 score counts again in Lean before releasing aggregates.
Only aggregate counts leave the runner. The roles have no tools,
training or human data in the exercise.

```sh
bash calibration/hermes_desk/p048b/check.sh
python -m pytest tests/test_parallax_048b.py -q
```

[Public replay](Published.lean) checks the 288 input and answer encodings,
necessary bounds on the released counts and the two decision thresholds.
It uses native evaluation for the finite grid. The hosted run also checked
the anonymous response rows in Lean before discarding them. Public margins
cannot reconstruct individual predictions or prove their provenance.
The final tree retires the collection trigger. No result here has been
independently reproduced.
