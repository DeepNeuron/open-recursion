---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2027-01-01"
  limitation_origin: unknown
---

# PARALLAX — The Geometry of Epistemic Admissibility

**Can a reader who receives only proposition P draw the same conclusion Q
as a reader who saw the full record?**

A checker sees a receipt selecting A and an independently established,
complete history through a named cutoff. The history still selects A.
The checker sends a colleague one sentence, “A was selected at issuance.”
Every word is accurate. The colleague cannot infer that A was still selected
at the cutoff. A later conflict fits that sentence too.

This generalizes the [late conflict](https://github.com/DeepNeuron/open-recursion/pull/496)
and [standalone presentation](https://github.com/DeepNeuron/open-recursion/pull/500)
cases raised by [Eshaan Jain](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8288405804)
and [VoiceScapee](https://github.com/a2aproject/A2A/issues/2670#issuecomment-8288545164).
The distinctions here apply even when all records are fresh. Evidence
about one matter needs a justified connection to a claim about another.

## Exact transfer rule

Work within a fixed background model. A proposition denotes the set of
states where it holds. Let E be the states compatible with the full record,
P the states described by the summary, and Q the desired target states.
A relation R supplies **all** possible continuations from a source state.
The rule requires coverage as well as truth.

$$
W_R(Q) = \{ x \mid R(x) \ne \varnothing \;\land\; R(x) \subseteq Q \}.
$$

For two stages take $W = W_R(W_S(Q))$. A missing continuation leaves a
coverage gap. A continuation outside Q supplies a counterexample. Both
withhold a guarantee, for different reasons.

Define P to be reusable for Q if E establishes P and **every nonempty
replacement record** establishing P also supports Q. With this definition
the exact interval of reusable summaries is

$$
\boxed{\varnothing \ne E \subseteq P \subseteq W.}
$$

The forward direction uses singleton replacements. If P admits even one
unsafe state, the record containing just that state establishes P and fails
to warrant Q. Conversely, every record confined to P stays inside W.
This is a worst-case guarantee. It assumes arbitrary nonempty subsets can
serve as records. Restricting which observations are possible can change
the necessary condition.

| What the checker finds | Interpretation |
| --- | --- |
| `empty_evidence` | No consistent source state. There is no positive warrant. |
| `premise_unproved` | A source state compatible with E violates P. Q might still follow directly. |
| `blocked` | E establishes P but a required continuation is missing or violates Q. |
| `evidence_only` | E supports Q. Replacing E by P loses that guarantee. |
| `transfers` | P suffices. At least one source outside P lacks the guarantee. |
| `background` | Every declared source already suffices. The record adds no required distinction. |

The output separates `direct` from `via_premise`. Its witness is a source
violating P, a failing path inside E or P, or, for `transfers`, a contrast
outside P. A gap witness identifies missing coverage and says nothing about
the truth of Q on that branch.

## How much detail must survive?

If E establishes P and supports Q directly, the weakest strengthening of
P that preserves the guarantee is $P \cap W$. Every usable strengthening
is a subset of it. The checker returns this set for `evidence_only`.
It retains every safe state P allowed, including states outside E.
Removing a live evidence state just to make the transfer succeed is forbidden.

Even this repair may be impossible to express. If a reader sees only
$v(x)$, a usable summary in that vocabulary exists exactly when E is
nonempty and

$$
\forall x \in E,\; \forall y,\quad v(y)=v(x) \implies y \in W.
$$

For sufficiency, accept precisely the observable values attained by E.
For necessity, any summary that accepts x must also accept all states
indistinguishable from x. The receipt example needs the distinction
between issuance alone and coverage through the cutoff. Rephrasing
“selected at issuance” cannot recover it.

## Why recording endpoints can lose a failure

| Model | Routine branch | Stress branch | Recorded successful endpoints | Verdict |
| --- | --- | --- | --- | --- |
| Complete | pass | pass | {pass} | transfers |
| Missing observation | pass | no continuation | {pass} | blocked |
| Contrary observation | pass | fail | {pass} | blocked |

Even recording **all** reachable endpoints cannot separate the first two
models. Both have the same composed relation. The missing observation
vanishes under ordinary relational composition. For a fixed source, the
two-stage rule is equivalent to checking the composed relation **and**
requiring every reachable intermediate state to have a successor.
The theorem `no_flat_judge` shows why the second check is indispensable.
The branches represent possible states that all require coverage. If they
were alternative methods from which a decision maker could choose freely,
a different quantifier would be appropriate.

## Reproduce

Run from the repository root with Lean 4.19.0, Python 3.10+ and pytest.

```sh
bash research/parallax/admissibility/check.sh
python -m research.parallax.admissibility.checker
python -m research.parallax.admissibility.audit
```

The [ten examples](cases.json) use lists of source states for `evidence`
and `premise`. Each relation is a list of pairs containing a state and its
successor list. Use an empty list to declare a gap explicitly. The second
relation declares the intermediate domain, `outcomes` the terminal domain,
and `goal` the acceptable outcomes. The Python CLI accepts a file of the
same shape. Omit `expected` for new questions. With expectations supplied,
it exits nonzero on a disagreement.

[Lean](Admissibility.lean) proves the interval, repair, expressibility and
composition results for arbitrary types. `Finite.license_correct` connects
the executable Boolean license test to the replacement-record definition.
Lean also replays the ten labels. It does not verify the Python parser or
the witness renderer.

The [tests](../../../tests/test_parallax_admissibility.py) enumerate maximal
paths forward, including incomplete paths, independently of the Python
checker's backward calculation. They try all nonempty replacement records
and all repairs in the binary space. There are 16 choices for each relation
and four each for E, P and Q, giving 16,384 models. The [shortcut audit](audit.py)
finds 174 cases where a full record's warrant is lost in the summary, and
170 disagreements from ignoring intermediate gaps. These are finite counts
under this model. They do not estimate real-world frequencies.

**Boundary.** A regression test removes a reachable failure from the declared
model. The same checker then accepts. No internal enumeration can establish
that the supplied relation lists every real possibility. The evidence,
background and bridges require independent justification. This model treats
deductive sufficiency only. It makes no claim about statistical support,
legal admissibility, causation or permission to act. The proofs and tests
share an author. External reproduction remains open.
