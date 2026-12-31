---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-30'
  limitation_origin: unknown
---

# The Geometry of Epistemic Intervention

[Independent Evidence](../independent_evidence/) allowed a bounded number
of incorrect dependency checks. Here a registry can conceal a real link
forever. Can we still discover the coupling by changing what we measure?

**Yes, under a specified response law and trusted control of the experiment.**
The registry can always say “no link”. One fixed downstream reader can also
return any bit on any round. We require neither truthful audit replies nor
probabilistic independence between faults.

| Goal | Hypotheses | Adaptive rounds | Fixed rounds |
|---|---:|---:|---:|
| Which pair is coupled, if any? | 7 | **4** | **5** |
| Which pair and at which of two sites? | 13 | **6** | **10** |

Each entry is an exact minimum worst-case budget for deterministic policies.
No finite number of input-only pulses locates the site. The second row
requires an additional intervention point. [Try the offline lab](explorer.html)
by saving and opening the page in a browser.

## What we actually observe

Four ports A, B, C, D start each round at zero. Pulse any subset. Either
the ports are separate or exactly one pair shares a latch. In that pair
each port takes the Boolean OR of their two inputs. Other ports copy their
own inputs. Read the outputs through a chosen permutation of four readers.
One round includes one pulse pattern, one routing and four simultaneous
bits. We do not charge separately for changing a route.

The controller knows what it commanded and can subtract that baseline
by XOR. A clean residual is zero unless the pulse splits the pair. In
that case the unpulsed partner lights up, producing one extra bit. The
fault is attached to one unknown **reader**, after routing. It can flip
its bit repeatedly, intermittently, or never. Its identity remains fixed.
The model permits coordination with a registry that can omit the link.

For example, pulse A and B and use the identity routing. Under AC,
raw ABCD outputs are 1110 and the commanded baseline is 1100. The
extra bit is C, reader 2, so the integer mask is 4 (zero-based indexing).
One observation can be faked. Rerouting changes which reader must account
for each discrepancy. Every surviving explanation must fit one and the
same faulty reader throughout the experiment.

### A direct counterexample

With fixed wiring, compare no link with a bad reader at A against AB
with a bad reader at B. Have A report the OR in the first world and B
copy its own command in the second. Every pulse produces identical raw
observations. Both registries can deny the link. This defeats arbitrary
adaptive repetition. A migrating reader could also erase every residual
by moving to the currently affected port.

### Why four rounds and five fixed rounds?

A pulse separates at most four of the six pairs. Across any four fixed
rounds, some pair is exposed at most twice. Two different faulty-reader
hypotheses can cover those two discrepancies, one in each opposing world.
The five-round witness separates every pair of competing topologies.

For an adaptive three-round policy, follow zero replies for two rounds.
Some pair has been exposed at most once. A fault in the linked world
can hide that response. The no-link world can imitate the final response
with its own faulty reader. The lower bounds already apply to just
distinguishing presence from absence. The upper bounds recover the pair.

The adaptive witness starts by pulsing AB, AC and BC with three different
routes. There are 14 ambiguous three-round histories. The last experiment
depends only on the replies. For example, residual masks (4, 0, 0)
leave three possibilities.

| Coupling | Faulty reader | Next possible residuals, pulsing CD with route (1,0,2,3) |
|---|---:|---|
| none | 2 | 0 or 4 |
| AC | 3 | 2 or 10 |
| BC | 1 | 1 or 3 |

The code can stop whenever only one label survives. The Lean witnesses
pad shorter paths. Time costs count complete rounds, not single bits.

## A shared cause or downstream copying?

Now the same OR coupling may occur upstream or downstream. Ordinary
input pulses give identical signals in both models, even without reader
errors. A bypass pulse enters after the upstream latch but before the
downstream copier. It reaches only the latter. The two sites are idealized
alternatives with identical end-to-end responses under ordinary inputs.

For a fixed schedule each injection point needs five rounds. To see why,
compare an upstream link against no link for input pulses, and against the
same link downstream for bypass pulses. The other kind of pulse cannot
help with each comparison. Two copies of the five-round schedule attain ten.

For the adaptive lower bound, take a pair the first pulse does not split.
Follow the clean upstream world's replies through four rounds. At most
three rounds can be informative, so one injection point exposes that pair
at most once. The corresponding rival can imitate this prefix with one
faulty reader. In round five the upstream world's reader can imitate the
rival. Thus five rounds cannot guarantee a verdict.

Six suffice. Use the three initial input probes above. If the prefix fits
a clean linked pair, pulse one endpoint through the bypass and route the
other through three distinct readers. Otherwise use the fourth input
probe and two bypasses selected from two candidate schedules. Python
searches those continuations against the live hypotheses. Lean checks a
finite exception table against every allowed world and reply.

## Scope and limits

The mathematical result concerns the identifying power of the permitted
experiments. It does not establish a real causal graph from agreement.
An unmodeled mechanism with the same interventions and outputs remains
indistinguishable. We assume trusted pulse delivery, reset, routing and
observation boundaries. If a cause can block its own propagation and
deny its existence, even perfect downstream sensing need not find it.
A second linked pair or multi-reader corruption falls outside this proof.
The model does not identify which reader failed.

[Intervention.lean](Intervention.lean) proves a general finite-menu
criterion. Whenever two differently labeled worlds have a common possible
reply to every allowed action, no adaptive policy identifies them. If
every conflicting pair admits a separating action, asking the whole finite
menu suffices. Worlds include persistent hidden state, and conditional
on that state any allowed responses may be combined across rounds.

[Bounds](Bounds.lean) and [Policies](Policies.lean) prove the seven-layout
result. [Audit](Audit.lean) proves the same optima with a possibly silent
registry and the failure controls. A registry allowed to fabricate
arbitrary links also permits silence, and the successful policies ignore
it. [Location](Location.lean), [Diagnose](Diagnose.lean) and
[Scheduled](Scheduled.lean) prove the two-site results without relying on
a registry. A silent registry provides the same lower-bound transcripts.

## Reproduce

Use Lean 4.19.0 with Std and Python 3.10+ with pytest. From the repository root

```sh
sh calibration/epistemic_intervention/verify.sh
python -m pytest -q tests/test_epistemic_intervention.py tests/test_epistemic_location.py
```

```python
from calibration.epistemic_intervention.planner import plan, invent
from calibration.epistemic_intervention.location import diagnose

print(plan((4, 0, 0)))    # table-based fourth probe
print(invent((4, 0, 0)))  # search for any equally decisive probe
print(plan((4, 0, 0, 2))) # AC
print(diagnose((0, 2, 8))) # bypass probe after a clean AB prefix
```

[The physical replay](../../tests/test_epistemic_intervention.py) clamps
raw reader outputs separately from the policy's bit-mask model. It covers
384 control settings, 448 adaptive fault paths with early-stop padding
and 896 fixed paths. [The two-site replay](../../tests/test_epistemic_location.py)
checks 3,328 six-round paths, 181 reachable initial histories and the
ten-round separator. Counts include truthful reports and repeat each
possible faulty identity. The checks use separate methods by the same
author. Lean verifies the abstract model and certificates. The Python
implementation, demo and physical assumptions are outside that proof.
