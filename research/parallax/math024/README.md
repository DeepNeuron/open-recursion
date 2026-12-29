---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
---

# PARALLAX-MATH-024 — Hidden Collective Order and Interaction-Only Transport

Can a loop reverse a signal whose distribution looks unchanged from
either side of the interaction? **Yes.** A cubic on six physical signs
does this. Repeating the construction yields constant-order response
with vanishing individual influences and increasing total degree.

[Argument](PROOF.md) · [Registration](../../../prereg/PRE-3524.yaml)
· [Results](../../../results/RES-3524.yaml) · [Exact panel](panel.json)

## One tree

Use two switches to select one leaf from each pair. Call the winners
$a,b$ and their respective siblings $c,d$. The output is

$$
Z=(ac+bd+ad-bc)/2.
$$

If the siblings agree, the output is $ac$. Otherwise it is $-bc$.
The [ABAB loop](../math022/PROOF.md) flips both winners and reverses
the output. Seeing the entire winning bank still leaves a fair sign,
as does seeing the entire losing bank. The switches are known in both
experiments. The [MATH-023](../math023/README.md) winner prediction
score is zero. Four of 65,536 ordered sign tables attain the minimum
physical $d^2M=9/2$ under these two blindness requirements, reversal
and absence of an invariant pair of active signs.

## What this means for Song–Yue

The same hiding can be imposed on **any** bounded seed for a constant
factor in $R=d^2 M/V^2$. A fixed odd projection retains at least half
the variance. Replace its signs by products of two or three independent
trees. The output has $R_{\rm new}\le162 R_{\rm seed}$ and reverses
on every loop. A uniform Song–Yue bound even in this restricted family
would imply the general conjecture.

There is a sharp limit on another observer. Fix any partition into
blocks of size at least two and reveal all their products. Even the
best nonlinear prediction explains at most **one eighth** of the
new variance. This includes blocks crossing trees. Section 4 of the
[proof](PROOF.md) identifies an optimal partition for every seed.
The partition must be fixed before observing signs. Reading each
tree with its full cubic decoder recovers the logical bits exactly.

In the explicit family of §6 the variance is at least $5/36$, the
degree is $9h$ and the maximum influence is at most $1/(6h^2)$ for
odd $h$. **At least $8/9$ of the loop score lies on degrees 6 to 9.**
This share tends to $1/(4\sinh(1/4))$, about 98.97%. High degrees
still matter for boundedness. The ratio stays bounded away from zero. No counterexample
or general lower bound follows.

## Verification

From the repository root, with assertions enabled and Python 3.12,

~~~sh
python3 research/parallax/math024/audit.py | diff -u research/parallax/math024/panel.json -
python3 research/parallax/math024/wave.py  # h, variance, band share, squared error, peak influence
python3 -m pytest tests/test_parallax_math024.py -q
bash research/parallax/math024/check-lean.sh /path/to/clean/mathlib4
~~~

[Local.lean](Local.lean) uses kernel reduction for the physical sign
and reversal checks, sparse expansion and weights, influences, and
the collision bound on the generated 203 partitions. The stronger
squared norm cap of $1/8$ fails on three patterns. The valid local
cap is $1/4$. The global one-eighth fraction comes from at least
three factors each contributing at most one half in norm.

[Transport.lean](Transport.lean) covers the cubic cancellation,
odd-part and averaging algebra, general finite tensor contraction,
iteration, survival, weighted aggregation, ratio arithmetic and
the moment and low-band implications. The [workflow](../../../.github/workflows/parallax-math024-lean.yml)
pins Lean and Mathlib 4.19.0 and checks 20 declarations. The partition
generator's completeness, Walsh interpretation, construction of the
tensor network, logical substitution, degree and influence derivation,
optimality, analytic estimates and end-to-end reduction remain written
mathematics. The registered panel and [additional tests](../../../tests/test_parallax_math024.py)
are same-author checks. Independent reproduction is pending.
