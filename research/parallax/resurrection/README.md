# PARALLAX XVI — The Resurrection of a Forgotten Meaning

*If the maker, the vocabulary and the originating experience disappear, what can an experiment recover?*

Imagine finding two marked parts and two sockets. Both assemblies work.
Their first few responses agree. One assembly suppresses a subtle
discontinuity. The other enhances it. A maker building a quiet instrument
and a maker building a sensitive detector could have left identical parts.

**The successor can recover a use for the distinction. Its original purpose
requires evidence that distinguishes the makers.** In this example four
successive coefficients of an interaction suffice in the worst case.
Even the entire physical response can leave the purpose unresolved.

[XV](../inheritance/) supplied a shared convention. Here a mark only lets
us tell the two parts apart. The successor names them A and B arbitrarily.
No historical decoder, source record or preferred assembly is supplied.
The successor does supply a model class, an experimental interface and
a candidate objective. This is a synthetic inverse problem.

## A worked experiment

Put A and B into sockets 0 and 1 in both orders. At each order of the
expansion, add the two straight readings and subtract the two crossed
readings. Any additive part or socket effect cancels. Swapping the names
of the marks negates the contrast and exchanges the two assembly names.
The physical recommendation stays the same.

Consider two admissible devices. The columns below are consecutive
normalized tail coefficients. Both have three earlier zeros.

| Device | First | Second | Third | Fourth | Smaller jump near zero |
|---|---:|---:|---:|---:|---|
| Straight rate 1, crossed rate 2 | −2 | −5 | −11 | −23 | Straight |
| Straight rate 4, crossed rate 3 | −2 | −5 | −11 | −17 | Crossed |

Both use amplitudes 1 and 3. Even the signs of the first four entries
alone would fail. Exact values at the fourth separate the devices.
The lower bound is for **prefix access to this contrast**. It does not
count individual readings as experiments. It does not cover an instrument
able to read a pole directly, access isolated interaction spectra or skip
to an arbitrary order. Individual cells are used to form the contrast,
then discarded.

## Putting resurgence to work

The motivation is Deep Prasad's proposal that an interaction may leave a
trace absent in either part in isolation. See *Consciousness Functor,
Geodesic Coordination, and Resurgence* (2025), §§7–9, and the public
[Runiversic essay](https://deepprasad.substack.com/p/a-theory-of-everything).
We instantiate that idea with a solvable model. The broader physical and
consciousness proposals are outside this result.

Use the Borel convention taking the coefficient of x^(k+1) to the coefficient
of ζ^k divided by k!. Let t = ζ/60. Assume the Borel transforms of the four
cells have additive row and column polynomials. In addition, cell A0 contributes
the straight interaction and A1 the crossed interaction. The other cells have
no such terms. In the alternating square the surviving transform is

```math
\widehat D(\zeta)=t^3\left(\frac{u}{1-at}-\frac{v}{1-bt}\right),
\qquad a,b,u,v>0,\quad a\ne b.
```

The two poles lie at 60/a and 60/b. The polynomial backgrounds have no
jumps. The cubic delay and scale are chosen for this example. In each
assembly the associated formal expansion grows factorially. Remove k!,
multiply by 60^k, and start at k=3. The resulting moments are

```math
m_n = u a^n-v b^n,\quad k=n+3.
```

The generator returns raw factorial coefficients pre-scaled by 60^k.
This normalization is exact. Factoring out k! and recovering two exponentials
is a classical Prony-type calculation. **The resurgence step** connects the
recovered singularities to a response across a Stokes direction. With
lateral Laplace kernel exp(−ζ/x) for positive x, the pole of the straight
term has residue −60u/a⁴ before the exponential factor. The absolute
difference between its two lateral sums is

```math
J_{a,u}(x)=2\pi\,60\,\frac{u}{a^4}\exp[-60/(a x)].
```

Apply the same formula to the crossed term. This follows by the simple-pole
residue calculation in [Dorigoni, Example 4, Eqs. 4.3–4.7](https://arxiv.org/abs/1411.3585),
with the cubic numerator and scale included. The smaller rate gives the
smaller magnitude for sufficiently small positive x. The result concerns
this specific jump observable. It says nothing by itself about mechanical
stability, safety, utility or actual ancient instruments.

## Why four suffice

Write S = a+b and P = ab. Then m(n+2) = S m(n+1) − P m(n).
The determinant m₀m₂ − m₁² = −uv(a−b)² is nonzero. Solve the two equations
from the first four moments for S and P, take the roots of the quadratic,
and solve for the two weights. The positive weight identifies the straight
pole and the negative weight the crossed pole. Equal rates or zero amplitudes
break this argument. Small determinants and measurement noise are outside
the exact guarantee.

[The Lean proof](Moments.lean) takes a different route. Subtract q times
a sequence from its one-step shift to eliminate a term of rate q. If two
models agree for four entries, three such operations can isolate any rate
missing from the other model, contradicting equality. The signs fix the
ordering. This argument covers distinct integer rates with positive
integer amplitudes beyond the tested grid. The two devices above prove
worst-case sharpness.

## Census and attacks

All 1,080 ordered devices use distinct rates from 1 through 6 and independent
amplitudes from 1 through 6. Each prefix cell contains all devices with the
same observed prefix. A decision is determined when every member recommends
the same assembly in the small-x limit. Counts below are devices except
the transcript column. They are counts over this grid, not probabilities.

| Tail entries | Transcripts | Unique device | Decision determined | Decision ambiguous |
|---:|---:|---:|---:|---:|
| 0 | 1 | 0 | 0 | 1,080 |
| 1 | 11 | 0 | 0 | 1,080 |
| 2 | 414 | 172 | 960 | 120 |
| 3 | 1,024 | 968 | 1,024 | 56 |
| 4 | 1,080 | 1,080 | 1,080 | 0 |

After just two entries, 788 devices already permit a decision while their
precise mechanisms remain ambiguous. A reader entitled to the grid prior
can stop at the first unanimous prefix. Inversion recovered all 1,080
ordered devices, predicted all 2,160 held-out moments and passed every
mark-swap and additive-background control.

1. **Finite scale.** Set 1/x = j log 2. Remove the common factor 120π.
   The exact comparison uses u/(a⁴ 2^(60j/a)). For j = 1 there are 24
   reversals and no ties. Straight (6,1) beats crossed (5,6) at j = 1,
   then loses at j = 2. At j = 2 and 3 there are no reversals.
   [Scale.lean](Scale.lean) additionally proves agreement for all integer
   j ≥ 2 on this grid. Numerical contour quadrature of 108 individual
   jump factors agreed with the formula to relative error below 1e−10.
2. **A missing mode.** Add t^K/(1−7t) to the assembly previously preferred,
   taking K beyond any observed order. Earlier coefficients are unchanged,
   yet the new pole at 60/7 dominates the previous jumps as x tends to zero.
   Even perfect held-out tests at finite depth cannot establish the
   two-pole premise. Lean checks the delayed coefficient equality and
   first departure. The pole-asymptotic statement is analytic.
3. **Beyond all orders.** For λ positive, adding C exp(−λ/x) to both
   lateral realizations of one response changes its absolute value in
   general, leaves every power coefficient unchanged and cancels from
   its jump. A reconstructed jump does not specify the physical completion
   or a free boundary condition. This is an analytic counterexample.
4. **Conflicting intentions.** Duplicate each device with two possible
   makers. One wants to suppress the jump, the other wants to amplify it.
   Both leave identical experimental interfaces. Any fixed binary strategy,
   even with adaptive physical probes, gets exactly one of each pair right
   if forced to guess. A rule that always recommends the quieter assembly
   matches 1,080 of 2,160 historical choices. This is a paired construction,
   with no estimate of real-world frequencies.
5. **An actual historical observation.** A reliable record of which
   assembly the maker selected resolves both possible intentions given a
   known strict choice rule, the same operating regime, free choice and
   only those two motives. It resolves all 2,160 synthetic cases. Invert
   the record and the same inference gets zero correct. With unknown
   polarity, opposite histories collide again. The historical assumption
   does the work. No experiments on the present device supply that record.

## Reproduction and scope

[H-6836](../../../hypotheses/H-6836.yaml) · [PRE-6836](../../../prereg/PRE-6836.yaml) ·
[RES-6836](../../../results/RES-6836.yaml). From the repository root with
Lean 4.19.0 Std and Python 3.12 on PATH

```sh
bash research/parallax/resurrection/check.sh
python -m pytest tests/test_parallax_resurrection.py -q
```

- [Moments](Moments.lean), [Purpose](Purpose.lean) and [Scale](Scale.lean)
  provide the checked algebra, information limits, adaptive history
  obstruction and finite-scale comparison. [Axioms](Axioms.lean) reports
  dependencies for 11 results. Complex analysis, quadrature and physical
  interpretation remain outside the Lean proofs.
- [Generator and inverse](experiment.py) use four-cell contrasts and
  rational jump comparisons. [Lean replay](Replay.lean) uses the recurrence
  and integer cross multiplication. Each row includes six moments, three
  scale outcomes and one digit per later device. Digits record common
  prefix length through four plus five for opposite limiting actions.
  Comparison covers 582,660 unordered pairs.
- [Controls](attacks.py) include numerical contour integration and paired
  histories. [Counts](counts.json) and [interventions](controls.json)
  freeze the outputs. **Same-model evidence pending independent reproduction.**
  CLEAR v1.0 supplied earlier advisory context in the series. No model
  runs, training, live decisions or changes in governance authority.
