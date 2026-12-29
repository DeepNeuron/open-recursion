# PARALLAX · The Minimum Sufficient Past

What should an agent remember if it must predict what each possible action
will do, then keep predicting after it acts?

Consider two histories that look identical now. Try the same future actions
in both. If **any** finite sequence produces different consequences, the
agent needs a way to tell those histories apart. If every sequence agrees,
one memory label can serve both. This is deterministic transducer
minimization (the same residual idea as Myhill–Nerode), applied to a
memory budget with a free observation. We do not claim a new minimization
principle.

## The exact budget

Assume a deterministic, total transition table with an admissible initial
history, a fixed action alphabet and an exact prediction requirement.
Include the next visible observation in each output along with the consequence
of interest. Encode illegal moves and termination explicitly, including their
subsequent behavior. Restrict to reachable states if the initial state is fixed.

Let F(s) map each finite action word to its output trace. Within each
current observation v, count the distinct F(s) realizable there. For finite,
nonempty systems, with fixed-width memory and the current observation
available at no cost,

    K = max_v |{ F(s) : view(s) = v }|
    bits = ceil(log2(K))

K = 1 costs zero bits. The maximum matters because labels can be reused
under different visible observations. It presumes the initial code can be
supplied or computed from the available history. It excludes the decoder,
the model and computational costs. Partial sensing can make encoding
impossible. This is a worst-case exact budget, independent of frequencies.
No claim about minimal statistical prediction, average code length or
unobserved randomness follows.

[Minimum.lean](Minimum.lean) proves the criterion in terms of injections
into an arbitrary memory type, including infinite ones. A valid code must
support a single-valued output and next code for each reachable
(view, code, action). Induction forces all future traces to agree on each
such state. Conversely the first output and residual after an action are
determined by the predictive function. Inject the functions separately
within each view and this gives a consistent online code. Classical choice
selects representatives and codebooks. [census.py](census.py) constructs
the finite version by refinement. The finite bit formula is the counting
corollary. The Lean file does not formalize Python execution or the census.

## Three ways the obvious shortcut fails

1. **Keep only recent events.** Write one bit, then idle k times. The last
   k action/output pairs agree for either bit. A read distinguishes them.
   Lean proves this for every k and proves one bit sufficient.
2. **Keep only what predicts the next move.** A tape of n Boolean values
   exposes its head first. Reading n times recovers the entire tape, so an
   ongoing predictor needs distinct initial labels for all 2^n tapes even
   though one bit predicts the next read. Lean proves injectivity on
   equal-length tapes. A separate reachable shift-register test checks
   every bit string for n = 1 through 8, including the 256-state case.
3. **Save the entire available log.** If acquisition erased a relevant
   distinction, every encoding of that log still collides. Lean proves
   this obstruction in `erased`. A retry after a lost acknowledgment is
   a simple example. An independent receipt could distinguish the cases.

In [OpenSpiel #1679](https://github.com/google-deepmind/open_spiel/issues/1679#issuecomment-8171517270)
move 114 draws only one of two matching positions under the proposed
repetition rule. One bit separates those two histories for this question.
That is a lower bound for any exact predictor facing the pair, with no
claim of global sufficiency for checkers.
[PettingZoo #1461](https://github.com/Farama-Foundation/PettingZoo/pull/1461#pullrequestreview-6539096371)
illustrates loss before recording. Both are motivating earlier reports.

## H-6917 · preregistered finite check

All three states are allowed initial histories. Two actions each emit a bit
and move to one of three states. Constant observation gives 6^6 labelled
tables, equally counted. One implementation refines immediate output rows by
successor classes until stable. Another searches the ordered pair graph
breadth first, replays each returned witness and enumerates every shorter
word to check minimality.

| Immediate labels | Ongoing labels | Machines |
| ---: | ---: | ---: |
| 1 | 1 | 2,916 |
| 2 | 2 | 8,100 |
| 2 | 3 | 18,144 |
| 3 | 3 | 17,496 |

**7/18** of the tables need an extra label (one bit becomes two).
Of 139,968 unordered state pairs, 104,976 first differ after one action,
18,144 after two, and 16,848 never differ. Zero disagreements. The
denominator describes labelled tables only. It is not a prevalence estimate.

A hand count checks the gap. Choose the singleton state in 3 ways and
different two-bit output rows for the singleton and pair in 4 × 3 ways.
For one action, 15 of 27 destination triples preserve the pair's partition.
The pair must both land in the two-state block or both in the singleton
(4 + 1 choices), while the singleton can go anywhere. At least one action
breaks the pair in 27² − 15² cases. Multiplying gives 18,144.

Exploratory [colored.py](colored.py) adds all eight assignments of a free
binary observation to each table. Direct search over the five possible
partitions of three states checks readout and update consistency and finds
the same minimum on all 373,248 instances. In 258,336 cases three global
classes fit two labels. [colored.json](colored.json) gives all cells as
global classes → paid labels. These implementations share an author.

## A sales causality benchmark

[sales.py](sales.py) uses synthetic conversion outcomes under two choices,
send a reminder or withhold it. With two ordered leads and all potential
outcomes known to an oracle, there are four possible response types per
lead. The free observation is the remaining queue length. One step needs
four labels. Predicting the entire queue needs sixteen, as the tests check.

The oracle assumption is decisive. Among five leads all sent reminders,
three converted. Completing the five missing no-reminder outcomes in all
32 ways gives a mean effect from −0.4 to +0.6. The same logged success
rate admits opposite signs. A randomized holdout could estimate an average
effect under appropriate assumptions. It would still leave individual
counterfactuals unobserved. No actual contacts or CRM operations are used.

## Replay

From the repository root with Python 3.12, tools/requirements.txt and
Lean 4.19.0 on PATH, run `bash research/parallax/past/check.sh`.
This checks the proof, census, observation sweep and synthetic tests. See
[application notes](probes/README.md) for the OpenRA report comparator,
the separate pinned-source probes and their limits. They are outside
the registered census. Status is author-reported pending independent replay.
