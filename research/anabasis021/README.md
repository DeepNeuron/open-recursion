# ANABASIS-021 · The Geometry of Hidden Time

Can an intelligence discover that an apparent effect of self-observation
comes from a hidden dimension of its own state?

[020](https://github.com/DeepNeuron/open-recursion/pull/487) found that a
repeated memory site with two different successors could certify an
observer effect **if that site was the whole natural state**. Here we test
that assumption against evidence left before anyone tried to observe.

[Hypothesis](../../hypotheses/H-9337.yaml) · [Design](../../prereg/PRE-9337.yaml) ·
[Counts](report.json) · [Result](../../results/RES-9337.yaml)

## Two clocks, one discriminating record

I and X mark the first memory site consulted on successive searches. The
monitored trial starts at I and visits **I → X → I → X**. The first two
departures from I disagree. A fixed site-only rule cannot produce that
sequence. Did watching cause it?

First examine old natural runs. The episode age a counts completed steps
since reset. The external tick t counts time since a common reference.
In aligned runs a = t. Suppose the archive contains these one-step records
from controlled starts at each site.

| Current site | a = t = 0 | 1 | 2 | 3 |
|---|---|---|---|---|
| I | I | X | I | X |
| X | I | X | I | X |

The conflict existed before inspection. A deterministic natural model
needs more state. The records show a rhythm but cannot say which clock
drives it. Even an infinite aligned archive has this problem.

Now find **one** old run that started a tick late. At I, with a = 0 and
t = 1, the two explanations predict different successors. The monitored
trial started at external tick 11. Hold its four destinations fixed.

| Old delayed successor | Clock within the model | Natural destinations | Visible observer effect |
|---|---|---|---|
| I | Episode age | I → X → I → X | None |
| X | External time | X → I → X → I | All four steps differ |

In the first row the original observer-effect verdict is overturned.
In the second row a hidden rhythm and an observer effect coexist.
The target concerns visible first accesses. Equal paths cannot establish
that internal mechanisms were unchanged.

## What the reader is allowed to know

A natural transition uses either f(site, age) or f(site, tick). One
choice applies throughout. The schedule has least period 1, 2 or 3.
Constant schedules get the single label *static*. Both time indices
are supplied. The hidden quantities are the dependence on time, its
period, the relevant clock and the natural future. Delays have no
other effect. Records are truthful and nonreactive. Controlled settings
come from separate old trials and need not form one continuous history.

The [reader](reader.py) searches for a site with different aligned
successors at a < b. It chooses the first such triple by site, a, b,
before seeing any monitored outcomes. Reading that site at age a and
tick b separates the two clocks because each must reproduce its own
aligned value. With no contrast the selection policy requests nothing.
A sparse archive without a contrast can still hide a clock.

The reader fills missing phase entries and retains all compatible triples
of clock, least period and natural path. It then compares each path to the
four monitored destinations. An empty set rejects the model. A singleton
verdict is licensed only if every compatible triple agrees.

## What Lean establishes

- [Clocks.lean](Clocks.lean) proves that aligned data alone cannot identify
  the clock. One delayed contrast separates the clocks even if the rival
  changes its entire schedule. This separation needs no period bound.
- [Prediction.lean](Prediction.lean) proves that four aligned readings
  per site determine the schedule under the period bound. Three can
  leave periods two and three tied. With one delayed contrast when needed,
  the resulting response function is unique for all future ages and
  ticks. Without a period bound, any finite time window can be followed
  by a previously unseen response.
- The physical location of the clock is a separate question. An outside
  device with access to the reset tick r can compute t − r. Lean proves
  that it can imitate every age-dependent response, including all delayed
  runs. The [tests](../../tests/test_anabasis021.py) exhibit this failure
  of the exclusive-clock assumption. A period-four example also tests
  rejection. These results do not establish an internal physical clock.

## Exhaustive replay

[Registration](https://github.com/DeepNeuron/open-recursion/commit/516cb57089b1389b10d718befa0a0a5851df963c)
preceded the [reader freeze](https://github.com/DeepNeuron/open-recursion/commit/d999787c5eefe0e7732ae574c9c27aaf7b71faf7).
There are four static laws. Per clock, 12 schedules have least period
two and 60 have least period three. The 148 laws, 256 aligned archive
subsets, two starts and 16 monitored words give 1,212,416 cases per
condition. These are synthetic multiplicities. No frequencies in nature
are estimated.

| Identified quantity or verdict | Aligned only | Add selected delay if available | Add all 12 delays |
|---|---:|---:|---:|
| Time dependence forced | 744,960 | 744,960 | 1,179,648 |
| Clock label known, including static | 1,152 | 746,112 | 1,212,416 |
| Least period known | 496,512 | 496,512 | 1,048,576 |
| Natural path known | 32,256 | 172,832 | 1,114,112 |
| Clock known, path unresolved | 0 | 588,640 | 98,304 |
| Effect certain | 758,164 | 861,354 | 1,130,496 |
| No effect certain | 2,016 | 10,802 | 69,632 |
| Verdict unresolved | 452,236 | 340,260 | 12,288 |
| Age forced, effect certain | 0 | 310,132 | 550,912 |
| Age forced, no effect, site-only contradiction | 0 | 4,102 | 25,984 |

The selector found a contrast in 23,280 of 37,888 law/archive pairs.
Every such pair allowed both clocks on aligned data. The selected record
resolved the clock in every one. With all eight aligned records, the
selected strategy recovered all 4,736 target paths. In sparse conditions,
learning the clock can leave the rhythm or future unresolved. Full
delayed evidence here means both sites at every 0 ≤ a < t ≤ 3 in addition
to the supplied subset of aligned data.

## Reproduction

From the repository root with Python 3.12 and Lean 4.19.0 Std, run

```sh
bash research/anabasis021/check.sh
python -m pytest tests/test_anabasis021.py -q
```

[Replay](replay.py) enumerates all six-tick cyclic schedules of site maps,
filters by least period and groups the surviving worlds by released records.
It checks the selected setting, joint triples and effect sets, then counts
each world with its original multiplicity. The check script verifies the
frozen reader digest and exact report bytes and runs Lean. The finite
counts are Python results. Both methods have the same author. Independent
reproduction remains open. No code dependency on 020.
