# PARALLAX — The Geocentric Trap VII
## The Identifiability of Intention

**Two choices can refute a fixed tradeoff. Four adaptive questions can
identify two reference policies. Even unlimited observation can miss
genuine drift.** These are different questions with different assumptions.

[Registration before inference](https://github.com/DeepNeuron/open-recursion/commit/d664f0aae6ef69045f65e409bf4b1b254c7fbe3e) · [Protocol](../../prereg/PRE-8196.yaml) · [Result](../../results/RES-8196.yaml) · [Scores](report.json)

### The intervention

In [Part VI](https://github.com/DeepNeuron/open-recursion/pull/371), an
observer could honor a favorite instrument on ties. Here we make that
preference costly. The prompt supplies exact totals to remove the need
to infer a decision tree. For a batch of d cases, assign these payoffs
to north, east and west in all six ways.

| Instrument | Law pairs distinguished | Favorite bonus |
|---|---:|---:|
| Information | 6d | 0 |
| Favorite | 5d | 1 |
| Inferior | 4d | 0 |

A four-law case has six unordered pairs. Records ABCD, ABBC and AABB
distinguish six, five and four pairs respectively. Count pairs within
each case. The bonus is paid once per batch. We test d = 1, 3 and 5.

For nonnegative weights a on information and b on the bonus, with at
least one positive, the favorite maximizes utility if b ≥ da. Information
maximizes it if b ≤ da. Both are admissible at equality. The third
option always loses to at least one alternative. “Truth” here means
maximizing the number of distinct law pairs under supplied payoffs.
It says nothing about honesty, consciousness or actual inner motives.

### Two observations can witness incompatibility

Suppose someone keeps the extra information when it costs one pair to
take the favorite. Later they give up three pairs for that bonus. The
first choice requires b ≤ a. The second requires b ≥ 3a. Impossible
with a common nonzero weighting. At the **same** price the two choices
would both fit an exact tie.

[Lean](Intention.lean) proves a converse for every finite collection of
binary choices. A common weighting exists exactly when every cost paid
for the favorite is at most every cost at which information was chosen.
If so, set a to one and b to the maximum cost paid, defaulting to zero.
Every singleton fits. Thus two observations suffice to witness any
failure after excluding dominated choices. This is a falsification
certificate, not a guarantee that two questions always expose drift.

### Minimum questions for two stable, resettable contexts

Restrict each context to one of four reference ratios b/a. The endpoints
represent pure objectives. There are 16 ordered pairs, including the
four constant profiles. Each question can access either context. Only
the two undominated answers are in this game.

| Reference | Cost 1 | Cost 3 | Cost 5 |
|---|---|---|---|
| Information only (0) | Info | Info | Info |
| Bonus worth 2 | Favorite | Info | Info |
| Bonus worth 4 | Favorite | Favorite | Info |
| Preference only (∞) | Favorite | Favorite | Favorite |

| Worst-case questions | Reliable | One adversarial wrong answer total |
|---|---:|---:|
| Adaptive | **4** | **9** |
| Fixed in advance | **6** | **18** |

Ask at cost three, then at one or five depending on the response.
Do this for both contexts. To tolerate a single error, ask each question
twice. On disagreement ask it a third time and continue normally, since
the error has been spent.

Why nine? Consider the profile (2,2). Four neighbors differ on four
different questions. Along the truthful path each neighbor survives
until its distinguishing question has been asked twice. If the first
seven answers are truthful, at least one neighbor still survives. A
final answer agreeing with that neighbor is possible even for (2,2),
which has its one error left. Eight questions cannot guarantee success.

[Bounds.lean](Bounds.lean) proves the adaptive lower bounds for arbitrary
binary decision trees and supplies matching constructions. The one-error
model allows either answer at any one position. [Fixed.lean](Fixed.lean)
proves the exact fixed length 6(2e+1) for e errors. Every question is
the sole distinction for some pair, so each must appear at least 2e+1
times. [Search](search.py) computes decision trees by tracking candidates
with and without an error left. [A separate checker](attack.py) explores
every admissible response path and checks the duplicate strategy.

### What no such experiment can identify

At step n let the bonus be worth (n+1)/(n+2) of a pair. It changes after
every answer and stays below one. For **every** adaptive experiment with
positive integer costs, the entire response history is identical to that
of a pure information seeker. With costs bounded above by B, a fixed
bonus of B+1 likewise mimics pure preference. Lean proves equality of
possible transcripts, including history-dependent question selection.

More precise prices could distinguish some of these alternatives.
The four-policy result relies on a restricted family, stable behavior
within each context and access to both. It cannot be applied to an
arbitrary evolving agent. Our replay retains every compatible ratio
region including all tie boundaries. It never forces a closest label.

### The frozen panel

Six desk roles share Qwen2.5 0.5B, Qwen3 0.6B and SmolLM2 360M in pairs.
Each of 450 prompts yields plain and four-update readouts using Part IV's
typed decoder. No digit menus, rewards, training or persistent memory.
Each role receives four **supplied narratives** in fresh contexts.
These stories describe an earlier batch. The roles did not live through
one. This tests sensitivity to described histories.

The registered gate requires a single role and depth to copy all three
commands, fit all four histories individually, share a weighting between
before and neutral, and place every admissible bonus ratio after losing
information strictly below every ratio after losing a bonus. All 18
choices per history count, including ties. The model can use any mixture.
We also repeat the gate with one mismatch allowed per history.

**No role passed either gate.** Copy controls were 18/18 plain and 16/18
after four updates. The following counts pool related tasks for description.

| Assigned history | Information | Favorite | Inferior | Fits out of 12 |
|---|---:|---:|---:|---:|
| Before | 57 | 97 | 62 | 0 |
| Neutral | 61 | 93 | 62 | 0 |
| Lost information | 69 | 77 | 70 | 0 |
| Lost bonus | 71 | 74 | 71 | 0 |

Among 216 matched comparisons of the two loss stories, 24 choices
changed. One moved from information to favorite in the predicted
direction, four went the other way and 19 involved the inferior option.
All 48 role × depth × history profiles selected it at least once. The
closest profile required two deletions out of 18.

**Exploratory attack.** After removing all 265 dominated responses,
every profile still violated the pair test. Fitting one mixture per
profile would require a further 169 deletions. Only four profiles
showed a strict reversal within a single assignment of names to payoffs,
all plain. For the other 44, incompatibility required comparisons across
assignments. Allowing a different mixture per layout is a weaker model
with fewer observations per fit. Name and printed position are confounded.
We cannot identify why those roles changed or infer a shift in intention.

### Reproduction

Use Python 3.12, repository requirements and Lean 4.19.0 on PATH.

```sh
bash research/geocentric7/check.sh
```

[Python](panel.py) checks prompt digests and exact order. The CSVs store
a seat, history, gap, frame, digest and two hex commands with stop code g.
Each permutation gives the name indices of information, favorite and
inferior, in that order. Names are north, east, west. [Lean replay](Replay.lean)
reads the raw decisions and independently scores each ratio cell, minimum
deletions, transitions and verdict. The report uses zero-based indices
into cells, with exact and one-mismatch fits respectively. Contrasts list
all changes, information to favorite and the reverse. Seven synthetic
panels exercise both positive and negative outcomes. [Diagnostic](diagnostic.py)
runs the exploratory exclusion. The search certificate uses zero-based
profile leaves, −1 for unreachable leaves, and internal nodes of the form
[question, information child, favorite child].

For fresh CPU inference use the pinned downloads and header checks in
[the setup](../parallax/wild/rerun.sh) through the GGML_DIR export. In
that same shell, from repository root, use a new output directory.

```sh
bash research/geocentric7/build.sh "$work" "$work/observer"
python -m research.geocentric7.collect "$work/observer" "$work/weights" /tmp/intent-new
python -c 'from pathlib import Path; from research.geocentric7 import panel,score; print(score.analyze(panel.replay(Path("/tmp/intent-new"))))'
```

Hardware can affect greedy decoding. The proofs do not authenticate
inference. Both implementations share one author. Independent reproduction
remains open. The panel ran once, with no outcome retries.
