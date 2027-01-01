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

# PARALLAX — The Geometry of Epistemic Jurisdiction

**Can a reasoner discover where its own inference rule holds?** Sometimes.
A test can reveal a failure only if the reasoner has grounds to interpret
its answer. Those grounds can themselves depend on the rule under review.

[Admissibility](https://github.com/DeepNeuron/open-recursion/pull/501)
asked whether a summary preserves a conclusion under a given model.
Here the reasoner faces several candidate models. It knows which tests
each would permit and what they would report. It must learn the boundary
of a fixed rule without assuming the disputed parts of that boundary.

## Every pair is solvable. The three together are stuck.

Suppose an instrument makes a valid inference in exactly two of three
contexts. The unknown world names the context where it fails. A probe
using context A can test whether B fails, provided A is already known to
work. The other probes follow the same pattern.

| Candidate world | Rule holds in | Use A to test B | Use B to test C | Use C to test A |
| --- | --- | --- | --- | --- |
| a | B, C | blocked | no | yes |
| b | A, C | yes | blocked | no |
| c | A, B | no | yes | blocked |

If only b and c remain possible, A is reliable in both and the first probe
distinguishes them. The same argument works for either other pair. With
all three worlds live, **there is no justified first probe**. A blocked
cell cannot be read as an observed failure. That would supply an extra
observation channel.

Now add an independent check of whether A fails. A yes identifies a.
A no leaves b and c and establishes A as a usable context. The reasoner
can now use A to finish. The independent bit did not need to distinguish
b from c. It established which instrument the reasoner could rely on next.

The first two [fixtures](cases.json) give the blocked and repaired versions.
This table uses only three probes. The general construction below provides
all conditional equality tests.

## The exact criterion

For each candidate world $w$, let $J(w)$ be the set of contexts where the
rule is valid. A probe $p$ needs contexts $N(p)$ and returns a deterministic
bit $r_p(w)$ when usable. At a nonempty set $U$ of surviving worlds,

$$
p \text{ is usable on } U
\iff N(p) \subseteq \bigcap_{w\in U} J(w).
$$

Membership in this intersection establishes that a context is inside the
rule's domain. A context absent from every $J(w)$ is outside. The remaining
contexts are unresolved. Exact discovery requires the same domain in all
surviving worlds. Their identities may still differ.

Call a subset **closed** if every probe usable on it gives the same answer
throughout it. A closed subset with different domains is an obstruction.

**Discovery theorem.** A finite adaptive strategy identifies the whole
domain for every starting world exactly when no subset of the starting
worlds is an obstruction.

- Necessity follows because a probe justified on a larger set is also
  justified on its subsets. An obstruction therefore stays together down
  one branch of every justified decision tree. No leaf on that branch
  can declare one correct boundary.
- For sufficiency, whenever the remaining domains differ there must be
  a usable probe that separates the survivors. Both answer branches are
  strictly smaller and inherit the absence of obstructions. Repeat until
  the domains agree. This proves termination without optimizing cost.

**Repair theorem.** A menu of new, independently justified probes restores
discovery exactly when each inclusion-minimal obstruction has at least one
new probe taking different values on it. Every obstruction contains a
minimal one. Adding probes preserves the domain labels and can only break
closure, so checking the minimal sets suffices.

A single external check can split several obstructions at once. In
`two-independent-gaps`, the available checks each address only one of two
pairs. Both are required. In `one-check-covers-both-gaps`, a new check
separates both pairs and reduces the minimum to one. The checker minimizes
the number of distinct external checks made available, not the number of
observations along a path.

## Why testing small groups cannot settle the question

For any finite $n \ge 2$, use $n$ worlds and $n$ contexts. World $w$ has
exactly one failing context, $w$. A probe $(c,t)$ asks whether the world
is $t$ and may rely on context $c$ only if that context is valid.

Every proper subset omits some world $c$. Context $c$ is then known to
work and its tests can identify the remaining world. The full set has no
usable probe. Thus there is **no fixed size of smaller groups** whose
successful tests guarantee discovery for arbitrary larger models.

For this family any nonconstant independent binary test suffices. Each
answer rules out at least one world. This does not say that one bit
encodes the whole domain. It unlocks further, locally justified tests.

## Reproduce

Run from the repository root with Lean 4.19.0, Python 3.10+ and pytest.

```sh
bash research/parallax/jurisdiction/check.sh
python -m research.parallax.jurisdiction.checker
python -m research.parallax.jurisdiction.challenge
```

- [Jurisdiction.lean](Jurisdiction.lean) proves the criterion, the minimal
  repair theorem and the arbitrary-size family. Start at `discoverable_iff`,
  `minimal_repair_iff`, `full_impossible`, `proper_solvable` and
  `one_bit_suffices`.
- [checker.py](checker.py) returns a conditional plan with the current
  inside, outside and unresolved contexts at each node. On a stuck leaf it
  names a blocking world and prerequisite or a constant answer for each
  probe. `exact` says whether the entire subtree succeeds. `[[]]` means no
  addition is needed. `[]` means no available external set suffices.
- [Replay.lean](Replay.lean) recomputes the seven fixture answers by
  examining all world subsets after each external addition. The Python
  implementation instead searches for sets that split the original minimal
  obstructions.
- [Tests](../../../tests/test_parallax_jurisdiction.py) search adaptive
  decision trees directly for 65,536 models with three worlds, two
  contexts and two binary probes. Each model is tested with and without an
  independent test of world a. [challenge.py](challenge.py) exercises all
  494 nonconstant binary test assignments for sizes two through eight.

To supply a small model, pass a JSON file like [cases.json](cases.json) to
the checker. Each world lists its failing contexts. Each probe names its
prerequisites and the worlds where it would answer yes. Only entries for
usable probes matter. External checks have no prerequisites. The expected
obstruction and repair lists may be omitted. Enumeration is exponential.

## What the result assumes

The world list must cover reality. Probe prerequisites and deterministic
responses must be correct. The reasoner has a trusted way of applying the
subset and agreement checks. It does not establish that reasoning method's
own reliability. An external test's lack of prerequisites is an assumption
that needs justification outside this model.

A regression removes the world with a late conflict. The checker then
declares current scope established. That false confidence illustrates the
limit of internal discovery. The result does not cover omitted mechanisms,
noisy tests or probes that change the world. It grants no permission to act.

These are offline mathematical and regression checks. Lean does not verify
the Python implementation. The alternative algorithms share an author.
Codex (GPT-6) assisted with the proofs, code, tests and writing. External
reproduction remains open.
