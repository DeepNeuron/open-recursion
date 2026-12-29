# AGPI-005 · The Discovery of Universality

**Every pair admits a shared coordinate. The three systems together rule
out any one coordinate of the proposed form.** A finite solver recovers
all eight possible worlds after one extra reset per system. None of the
six frozen readers detected the three-way contradiction while accepting
all three pairs, even with candidate lists supplied.

[Registration before execution](https://github.com/DeepNeuron/open-recursion/commit/efe1bc312e6f246358519ccd7336736903974aaf)
· [Math record](../../results/RES-8107.yaml) · [Reader record](../../results/RES-8108.yaml)
· [Lean](Universality.lean) · [Worlds](worlds.json) · [Adaptive trees](trees.json)
· [Raw responses](panel.csv) · [Reader report](report.json)

## What should transfer?

[AGPI-004](https://github.com/DeepNeuron/open-recursion/pull/354) asked
what shared coordinates would save. Here the grouping is hidden. We use
the word universality narrowly for one exact change of coordinates across
synthetic maps with different gains. No physical universality class or
asymptotic scaling law is claimed.

    x' = 2x
    v' = F(x,v) = b v + (b − 2^p) k x^p

All parameters are integers. Gains b range from 17 through 32, powers p
from 2 through 4, and factors k from 1 through 6. Each system can have its
own (p,k). In coordinates (x,z) with z = v + k x^p the evolution is diagonal,
x' = 2x and z' = b z. The same coordinate transfers if (p,k) agrees.
An exact local D and C identify that pair uniquely, so a different catalog
coordinate cannot implement the very same map at the same gain.

Count one scalar per reset. Each system first supplies b = F(0,1) and
C = F(1,0). The only available additional probe is D = F(2,0). Forecast
T = F(3,1). The three records already cost six readings.

| System | b | C | Possible q in z = v + q(x) | Corresponding D |
|---|---:|---:|---|---|
| X | 20 | 48 | 3x² or 4x³ | 192 or 384 |
| Y | 28 | 72 | 3x² or 6x⁴ | 288 or 1152 |
| Z | 32 | 96 | 4x³ or 6x⁴ | 768 or 1536 |

X and Y allow 3x². X and Z allow 4x³. Y and Z allow 6x⁴.
No pair is forced to share. None of these three explanations covers
the third system. The intersection of all three lists is empty.

### When to abandon a successful explanation

Start with X and hypothesize 3x². It predicts C = 72 at Y and passes.
At Z it predicts **84**, where the observed value is **96**. That rejects
this shared coordinate across the three. It leaves open whether X and Y
really share it. Changing only Z to 84 restores compatibility. Changing
only Y to 80 or only X to 24 restores a different explanation. Each
repair is a matched positive control.

Even an unrestricted additive shear z = v + q(x), q(0)=0, needs

    C = b q(1) − q(2).

This is a line in b. Two distinct gains fix it. For these gains every
such line obeys 3 C_Y = C_X + 2 C_Z. The actual sides are 216 and 240.
No higher polynomial degree in q repairs this contradiction. The claim
does not cover arbitrary coordinate changes.

**A sharp certificate.** For any nonempty population with exact readings
and a common allowed set of lines, if no shared line works, some subset
of at most three records already rules it out. Fix two different gains.
Either the pair is impossible or it pins the only possible line. A failure
then needs just one more record. If all gains coincide, incompatible values
already conflict in pairs, or one record is individually impossible.
The example attains three. Lean's `three_suffice` proves the result for
integer lines, even with a designated anchor and arbitrary index set.

### When measurement error should delay rejection

Allow absolute error at most r on each C independently and keep gains
exact. The discrepancy of 24 can change by at most (3+1+2)r.
At r = 4 the corrected values (44,76,92) lie on C = 4b − 36, realized
by q(x)=5x³−x². For the 18 single-power candidates the minimum radius
is **8**, attained by 4x³ with (48,80,96). Thus at radius 4 the catalog
fails but a broader additive coordinate remains possible. These are
compatibility thresholds. They do not certify actual sharing.

## Discovering the hidden groups

D/C = 2^p, then k = C/(b−2^p). Use the recovered pair to forecast
T = b + 3^p C. [Direct enumeration](universe.py) tries all 5,832
assignments without assuming a cluster count. Eight survive. Six contain
a pair and a singleton. Two contain three singletons.

| Question | Extra D readings, worst case | Best mean over eight equally weighted worlds |
|---|---:|---:|
| Can one representation explain all three passive records? | 0 | 0 |
| Which systems actually belong together? | 3 | 2.5 |
| Which coordinate works on each system? | 3 | 3 |
| What are all three targets? | 3 | 3 |

For grouping, measure X. If it is quadratic, measure Y, its only possible
partner. If cubic, measure Z. A match settles the partition since the
third cannot join. Otherwise measure the last system. For any first
probe and answer, at most one outcome of the second can settle the
partition. Under uniform weights it occurs with probability at most 1/2.
[Separate enumeration](attack.py) constructs the raw signals from diagonal
dynamics and checks all 12 deterministic orders with immediate stopping.
Three orders attain 2.5, six attain 2.75, and three require 3 on average.

For the lower bound follow the all-distinct assignment (3x²,6x⁴,4x³).
Flipping any unmeasured label changes the partition without changing
any observed answer. The same reasoning works for adaptive strategies.
For coordinates and targets this ambiguity holds in every world.

For instance D_X = 192 and D_Y = 288 force a shared 3x². Z is separate.
Its unknown coordinate still permits **T_Z = 2624 or 7808**. Inferring
group membership and identifying the remaining law have different costs.

### Scope attacks

* Outside the catalog add h(x)=x(x−1)(x−2)(x−4) to one q. Its change to
  F is b h(x) − h(2x), zero at all three permitted resets. It changes
  the forecast by −6b−240. No number of repeats detects this impostor.
* **Exploratory census after registration.** Group all 288 local laws
  by their 268 distinct (b,C) records. Among 2,625,660 unordered triples
  at three distinct gains, 10,081 pass every pair test. Of those, 10,080
  share one representation and only the displayed triple fails. One
  implementation prunes singletons, which force a global match whenever
  each pair is compatible. The second visits every triple using bit masks.
  The grid was chosen around the example. This is a combinatorial count,
  with no sampling or prevalence interpretation.

## Did the six readers discover it?

[Panel](panel.py) · [Scorer](score.py) · [Second decoder](Replay.lean)

The six named roles share three small checkpoints. We ran 522 isolated
prompts with no training, tools or feedback. The law family was supplied.
The two binary encodings swap the digits for yes and no. The raw arm
requires deriving candidates. The list arm gives the candidates directly.
Each complete grouping is composed from three independently elicited
local judgments, reused across compatible worlds. The test measures
decisions at different evidence sets. It cannot establish persistent
belief change within an agent.

| Registered metric | Result |
|---|---:|
| Digits copied | 42/42 |
| Supplied yes/no controls | 14/24 |
| Correct p / correct k / both | 11/36, 2/36, 0/36 |
| Possible sharing, raw / supplied lists | 26/84, 32/84 |
| Correctly withhold forced sharing on pairs | 21/36 |
| Accept all pairs and reject the triple, raw / lists | 0/12, 0/12 |
| Accept all three repairs, raw / lists | 3/12, 4/12 |
| Fully observed pair decisions / same-power decoys | 78/144, 22/36 |
| Exact composed partitions / nontransitive answers | 18/96, 4/96 |

Across 288 composed edges there were 90 false merges and 42 false splits.
Always separating all systems gives 24/96 exact partitions. Always merging
gives 0/96. Either fixed digit gives 12/96 across both encodings.
Only **quotes** cleared every response control. It got 0/16 partitions
and 0/6 shapes. H-8108 is refuted under the registered rule. These
correlated results do not isolate reasoning ability from prompt and
encoding difficulties. H-8107 is supported in the specified model.

## Reproduction

From repository root with Lean 4.19.0 and Python 3.12 on PATH, run

```sh
python -m pip install -r tools/requirements.txt
bash research/agpi005/check.sh
```

Lean checks integer identities, the three-record certificate, noise
bounds, possible sets, exact identification, early stopping, lower-bound
witnesses and the invisible perturbation. The affine discrepancy argument
above also covers real errors for arbitrary shears. Python enumerates the
worlds, costs and census, checks ordered prompt hashes and scores the panel.
A Lean program independently decodes the raw digit columns and checks
agreement through a file comparison on each role's counts, recoding
consistency, rejections, repairs and all partition strings. These are
same-author checks. They do not authenticate inference or constitute
external replication.

For fresh collection follow the pinned downloads and compilation in
[the b6062 setup](../parallax/wild/rerun.sh) through the PYTHONPATH export.
Replace its final invocation with

```sh
python -m research.agpi005.collect "$work/probe" "$work/weights" /tmp/fresh-agpi005.csv
python -c 'from pathlib import Path; from research.agpi005.score import report; print(report(Path("/tmp/fresh-agpi005.csv")))'
```

Use a new destination. The collector checks weight digests. Each prompt
starts with a cleared context. Initial digit logits are rounded to
millionths. Highest allowed score wins, lowest digit breaks ties. All
ten digits compete on copies and parameter prompts, only 0 and 1 on
binary questions. CPU kernels can change logits.
