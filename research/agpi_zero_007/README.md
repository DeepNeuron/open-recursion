# AGPI-Zero 007 · The Geometry of Necessary Experience

[006](https://github.com/DeepNeuron/open-recursion/pull/433) found that a planner with complete current calibration could beat a rule transferred from history. Here we remove that information and price its recovery explicitly.

**A past distinction is necessary for a guaranteed decision exactly when erasing it leaves two admissible situations with the same available view and different required actions.** A complete story of the past can be dispensable even when information from it is essential. The task, permitted observations and error tolerance determine what survives.

[Hypothesis](../../hypotheses/H-8462.yaml) · [Preregistration](../../prereg/PRE-8462.yaml) · [Results and hashes](../../results/RES-8462.yaml) · [Replay data](report.json)

## A task where history earns its keep

Five cameras have fixed horizontal orientations. Yesterday an asymmetric target let us try both alignments for every pair. One setting passed and one failed for each pair. We recorded which setting won, with at most one winner inverted across the ten pairs. Today all cameras see a centered dot. Later we receive a request to align any two cameras. Reverse one image exactly when their orientations differ.

We must compress yesterday's information **before** knowing the request. Each permitted fresh comparison reveals whether one chosen camera differs from camera 0. Its identity can depend on the summary and request. A fresh comparison is reliable unless explicitly challenged. All historical information available later counts toward the memory budget, including any side channel in weights, names or logs.

The same decision procedure sees the same current inputs in each matched comparison. The difference is access to a historical summary. Two systems with identical total information and unrestricted computation cannot be separated by calling one experienced. The claim concerns exact binary decisions on all cases, with no abstention or average-case trade.

| Fresh comparisons allowed | Minimum persistent states | Fixed bits | Errors / decisions |
| ---: | ---: | ---: | ---: |
| 0 | 16 | 4 | 0 / 3,520 |
| 1 | 4 | 2 | 0 / 3,520 |
| 2 | 1 | 0 | 0 / 3,520 |

The 3,520 trials per policy cover 32 orientations, 11 fault patterns including no fault, and ten requests. Pass counts alone force 1,760 mistakes under uniform enumeration with no fresh observations. A camera and its mirror agree on the dot. Changing one camera can reverse the correct action without changing that view. A lucky guess on a particular run is always possible.

## How one fresh bit replaces two stored bits

Let x₁ through x₄ denote differences from camera 0. Recover each from the old direct report and three two-hop comparisons via the remaining cameras. The paths share no edge, so at least three of the four votes are right. The full archive therefore identifies all four relative bits, even if one report lies.

- With no fresh comparison, store all four. Each distinct pattern changes at least one request involving camera 0.
- With one, store the parity of x₁, x₂ and x₃, and store x₄. For a request involving two of the first three, read the remaining one and remove its contribution from the parity. For a request involving 0 or 4, at most one missing bit is needed. The new reading is chosen after the question arrives.
- With two, read the orientations of both requested cameras relative to 0. All historical distinctions can be forgotten for this task.

**Lower bound with one check.** Group relative patterns by stored state. Within one group, each camera is a column of bits, one per possible pattern. Normalize each column by flipping it if needed to start at zero. A decision using one chosen column can only be constant, copy it or invert it. After normalization, the difference of any two columns must therefore itself be one of the five columns, including zero. The columns are closed under binary addition.

Five columns can contain at most two independent generators. Three would require eight distinct combinations. Hence two column values distinguish every pattern inside a group. No group can hold more than four of the 16 patterns. At least four states are necessary, even for arbitrary nonlinear summaries and arbitrary Boolean decoders. A summary that also depends on the old fault cannot evade the bound, since the clean histories alone require it.

The exhaustive search tested all 65,535 nonempty groups. It found 16 valid singletons, 120 pairs, 160 triples and 40 groups of four. There are 70 ways to partition the 16 patterns into four valid groups up to label permutations.

## When forgetting is safe, and why

1. **Irrelevance.** Mirroring every camera changes no alignment. Absolute orientation was never identified by these observations. Also, which historical report was wrong cannot affect alignment once the relative pattern is known. A task requiring both alignment and retrospective fault identification would need 16 × 11 = 176 distinguishable profiles with no fresh checks. The 11 fault possibilities include a clean history.
2. **Redundancy.** Before interpreting the reports, some entries are recoverable from the others. A fixed set of retained comparisons works exactly when every two different relative patterns still disagree on at least three retained winners. Otherwise the two histories can each spend at most one inversion to produce the same reports.
3. **Recovery in time.** Fresh comparisons can replace the corresponding historical distinctions. If the only fresh reply may freely lie, any guaranteed policy must also work when that reply is fixed to false on every case. The four-bit requirement returns.
4. **Loss of persistence.** If all cameras are independently remounted with uniform orientations, yesterday's data have no predictive value for the new relative orientations. Reusing yesterday's correct answer errs on 5,120 of 10,240 old/new/request triples. The independence assumption is essential.

### Safe alone, unsafe together

Of the 1,024 fixed retention sets before decoding, exactly 26 work. Keep all ten, keep any nine, or keep eight by dropping two disjoint edges. No smaller set works. Two edges incident to one camera leave only two direct witnesses about that camera. This count concerns raw reports, separate from the four bits sufficient after decoding.

Erase 0–1 and 0–2. In world A the cameras all agree and 0–3 lies. In world B camera 0 is reversed and 0–4 lies. Both surviving records show only 0–3 reversed. They require opposite decisions on 0–1. Either deletion alone was safe. If two old reports can lie even the full archive fails, as witnessed by swapping the pairs of inverted reports 0–1, 0–2 versus 0–3, 0–4 in these worlds.

This criterion is goal-relative. Keep an audit trail when explanation, fault attribution or future questions are also required. Alignment alone provides no mandate to erase it.

## Verification

From the repository root with Python 3.12 (standard library), Bash and Lean 4.19.0 on PATH, run

```sh
bash research/agpi_zero_007/check.sh
python -m pytest tests/test_agpi_zero_007.py -q
```

- [alignment.py](alignment.py) separates compression from answering. [experiment.py](experiment.py) checks all observation projections and every possible group by enumerating its allowed one-read response columns.
- [independent.py](independent.py) shares no implementation imports. It builds groups from two generators, counts exact covers, and checks raw subsets by cuts. Its first draft undercounted valid pairs (80 instead of 120) by assuming each extended to a four-pattern group. Any two different patterns can be separated by one reference comparison. Adding the 40 missing pairs restored agreement without changing the primary scorer or the bound.
- [Experience.lean](Experience.lean) proves the general forgetting criterion, global flip invariance, no-read and one-read lower bounds, a matching one-read decoder, the one-error separation criterion and the freely unreliable read result. The zero-memory strategy follows directly from relative orientation. Python handles the finite deletion census, path voting, fault controls and [regression tests](../../tests/test_agpi_zero_007.py).
- The programs and proof have the same author. External reproduction remains open. This is a finite synthetic decision problem. It does not establish the necessity of subjective experience, an explicit explanation, neural training or a particular memory representation.
