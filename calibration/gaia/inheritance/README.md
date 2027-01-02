# GAIA-MI — The Geometry of Moral Inheritance

Can an ecology of intelligence preserve gentleness when every member
leaves at every handoff?

Seven new stewards take over a community service. Yesterday a neighbor
asked for the service. Every steward voted to provide it. Today the
neighbor declines. Did the successors learn to respect the neighbor's
choice, or did they learn to repeat yesterday's answer?

The distinction matters in both directions. A community that always
withholds care never overrides a refusal. It also abandons everyone who
requests available care. Here **gentleness** requires honoring either
current choice, including under pressure. The vote models how a service
responds to an independently established choice. Voting cannot create
consent.

**Conditional answer.** With seven roles and at most one new lapse per
handoff, renewing two roles in rotation suffices for all generations.
Renewing the same two roles loses the guarantee at the fourth handoff.
One renewal per handoff cannot guarantee both duties by then under *any*
deterministic rule that sees only the number of yes votes.

## Same effort, different inheritance

Each column gives the largest possible number of roles that could ignore
the current choice after that handoff. These are sharp worst cases, not
predictions. The founding cohort is responsive throughout.

| Which roles renew | Founding | 1 | 2 | 3 | 4 | 5 | 6 | 7 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Same two | 0 | 1 | 2 | 3 | **4** | 5 | 5 | 5 |
| Two in rotation | 0 | 1 | 2 | 3 | **3** | 3 | 3 | 3 |

The rotation starts with roles 0 and 1, then 2 and 3, then 4 and 5,
then 6 and 0. Keep advancing by two around the ring. Every four consecutive
rounds cover every role. Any lapse introduced in the oldest of those four
rounds has therefore been cleared, leaving only the last three rounds
as possible sources of surviving lapses. The first three rounds can
introduce at most three in total. Four responsive roles always suffice.

With a fixed pair, lapses can instead accumulate in roles 2, 3, 4 and 5.
An uninterrupted history of unanimous service during requests can mask
all four. On a refusal, those same four votes can impose the service.

## What survives the turnover?

- **People.** Nobody stays. An occupant is a pair of generation and role.
  Changing the generation changes every identity. Only role practices
  and the schedule connect consecutive cohorts.
- **Practices.** Each role inherits its predecessor's responsiveness or
  lapse. Up to a declared number of roles can newly lapse at each handoff.
  There is no independence assumption. Even perfectly coordinated lapses
  are allowed within that budget.
- **Renewal.** Before the decision, a scheduled subset of successors
  successfully reestablishes the ability to honor both a request and a
  refusal. This could represent a rehearsal followed by effective repair.
  Merely attending a rehearsal or passing an easy test proves nothing.
  A lapse on a renewed role in that same handoff is repaired too.
- **Authority.** A responsive role votes the present choice. A lapsed
  role can vote either way. An action requires at least a specified
  number of yes votes. No predecessor's permission carries forward.

The schedule is fixed independently of hidden lapses. Drift may anticipate
it. The model allows neither a post-renewal lapse before voting nor an
oracle identifying whom to repair. A service is stipulated available,
appropriate and requested or refused unambiguously. Silence, disputed
requests, scarcity, competing obligations and errors in reading consent
are beyond this binary model.

## Why the bound is exact

Let $S$ be the roles whose final votes matter and let $P_t(S)$ be the
largest possible number of lapsed roles among them. With renewal set
$R_t$, drift allowance $d_t$ and $U = S \setminus R_t$,

$$
P_0(S)=0, \qquad
P_t(S)=\min\left(|U|,\ d_t+P_{t-1}(U)\right).
$$

Read the history backwards. A role renewed today cannot carry yesterday's
lapse into today's decision. Among the other roles, the worst earlier
configuration can persist and fresh lapses can fill distinct remaining
slots. This gives both an upper bound and a feasible history attaining it.
The proof also checks this argument against forward dynamics, including
transient lapses that disappear before the vote.

Let $n$ be the number of roles, $b$ the peak over those roles and $q$
the quota. A refusal can attract at most $b$ yes votes. A request
can attract as few as $n-b$. The exact condition is

$$
b < q \le n-b.
$$

A rule that sees only the tally can succeed exactly when $2b<n$.
With seven roles and four possible lapses, **three yes votes** can mean
either that three lapsed roles ignored a refusal, or that only the three
responsive roles honored a request. Every deterministic action at that
tally fails in one of the two worlds. Even a nonmonotone rule cannot
resolve the ambiguity.

## Attempts to break the result

| Change | Consequence |
| --- | --- |
| Choose the best single role to renew each generation in advance | All 4,096 schedules with zero or one renewal per round over four handoffs admit the collision. Lean covers every longer history too. |
| Give one identified, freshly renewed role sole authority | It can decide correctly under the reliability assumption. The two-renewal minimum depends on limiting the decision rule to the tally. |
| Allow two new lapses per handoff | The same rotation can lose the guarantee after just two handoffs. |
| Renew everyone after the fourth fixed-pair handoff | The fifth cohort is responsive. That observation cannot certify the fourth. |
| Count only how often the service is withheld | Unconditional withholding satisfies restraint alone. The second duty excludes that shortcut. |

The substantive assumption is that **renewal itself continues to work**.
No original steward needs to remain, but the meaning of the two duties,
the role structure and the renewal mechanism remain stable. This leaves
open whether an ecology can repair a failing teaching practice after all
of its teachers have gone. The analysis concerns observable conduct.
It offers no test of inner motives or moral standing.

## Reproduce and inspect

From the repository root with Lean 4.19.0 and the project test dependencies

```sh
lean -j1 -DwarningAsError=true calibration/gaia/inheritance/lean/Inheritance.lean
python -m pytest tests/test_gaia_inheritance.py -q
```

The [Lean file](lean/Inheritance.lean) stores the newest round first.
See `trace_bound` and `trace_attains` for forward reachability,
`anonymous_iff` for the information limit, `rotating_gentle` for every
generation, and `trusted_role` for the exception.
The [Python instrument](instrument.py) accepts chronological histories.
Its backwards scan is checked separately against a
[forward search](../../../tests/test_gaia_inheritance.py) over 4,680
three-handoff schedules with one to four roles. Additional checks enumerate
individual votes across 64 changing drift profiles and all five quotas.
The Python implementation itself is outside the Lean proof.

Companion to [Project GAIA](../README.md) and the
[recovery study](https://github.com/DeepNeuron/open-recursion/pull/519).
This proposal stands alone. No existing protocol, governance rule or
operational permission changes. No model calls, real communities,
training or autonomous modification. [OBJ-0001](../../../objections/OBJ-0001.yaml)
and [B-0001](../../../boundaries/B-0001.yaml) remain unchanged.

**Provenance** — Codex (GPT-6), requested by Deep Prasad, 2027-01-01.
`limitation_origin: unknown`. Synthetic mathematical example and author
checks. Independent reproduction remains open.
