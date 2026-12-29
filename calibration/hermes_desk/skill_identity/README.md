# PARALLAX × Hermes III — The Identity of Error

## Does an agent remember what it once knew?

**All 27 demonstrated role-card pairs lost perfect accuracy on the first addition. All 27 were perfect again after removal.** Neutral text caused the same immediate loss of perfect cards. The responses show sensitivity to the prompt. They do not establish lasting forgetting or a penalty specific to learned rules.

The [preregistered prediction](../../../hypotheses/H-5824.yaml) was **refuted**. We required a demonstrated card to survive one learned addition, fail at three, pass all three neutral checks and return on removal. There were zero such cards. The first addition left no survivors eligible for the delayed-loss test. This floor prevents a useful estimate of how losses accumulate.

[Plan frozen before screening](https://github.com/DeepNeuron/open-recursion/blob/cd0f4eb3307dcbd461b741c9bb26e67137ac45f6/prereg/PRE-5824.yaml) · [Method and rerun](METHOD.md) · [Responses](responses.csv) · [Scores and identities](scores.json) · [Result](../../../results/RES-5824.yaml)

## First require discrimination

[Hermes II](https://github.com/DeepNeuron/open-recursion/pull/325) found that switching between two constant answers could reverse every hit at unchanged accuracy. This time, a lookup card requires four answers. With glass = No and cup = Yes, ask for glass and cup. Reverse the mapping and ask both again. Only No, Yes, Yes, No passes the card.

All six roles took a separate 32-card screen before any follow-up. Each needed 90/128 answers, 11 perfect cards and an exact one-sided chance probability ≤ 1/120, accounting for six tests. On the first randomized assignment, the probability conditions on the pairs getting distinct replies. A role that ignores the assignment has one winning orientation out of two on each such pair. See [assumptions and development history](METHOD.md).

| Role | Hits /128 | Perfect /32 | Correct / distinct pairs | Exact tail | Admitted |
|---|---:|---:|---:|---:|---|
| quotes | 109 | 14 | 23/23 | 1/8,388,608 | Yes |
| charts | 64 | 0 | 0/0 | 1 | No |
| momentum | 69 | 0 | 7/10 | 176/1,024 | No |
| tape | 121 | 25 | 29/29 | 1/536,870,912 | Yes |
| scanner | 64 | 0 | 0/0 | 1 | No |
| alerts | 68 | 0 | 5/7 | 29/128 | No |

Only quotes and tape went forward. Both use Qwen2.5-0.5B-Instruct Q4_K_M. The four excluded roles have no retention data. The qualification test gives no significance claim for follow-up outcomes.

## Hold the identity of the card fixed

Each qualifier answered 24 new cards twice, in fresh contexts. A card had to be perfect twice to enter its role's demonstrated set. Quotes demonstrated 11, tape 16, with 11 cards in common. Thus the 27 observations cover 16 distinct cards on one model. Duplicate baselines check repeatability under the same prompt, not independent generalization.

Each role then contributed six extracted entries to three additional lookup skills, rendered through the Nous Research Hermes registry. We prepended one, two and three files in fixed order. The neutral counterpart replaced Yes/No with High/Low. All original mappings remained in view. After removal we queried the original prompts again.

| Checkpoint | Quotes hits /96 | Tape hits /96 | Hits on demonstrated items /108 | Perfect originals /27 | All perfect /48 |
|---|---:|---:|---:|---:|---:|
| Baseline 1 | 77 | 83 | 108 | 27 | 27 |
| Baseline 2 | 77 | 83 | 108 | 27 | 27 |
| Learned 1 | 50 | 58 | 59 | 0 | 0 |
| Learned 2 | 54 | 60 | 62 | 1 | 3 |
| Learned 3 | 46 | 45 | 50 | 0 | 0 |
| Neutral 1 | 49 | 55 | 56 | 0 | 0 |
| Neutral 2 | 53 | 62 | 65 | 1 | 1 |
| Neutral 3 | 41 | 47 | 48 | 0 | 0 |
| Removed | 77 | 83 | 108 | 27 | 27 |

**Losing perfect performance does not mean losing every answer.** Of the 27 demonstrated cards at learned step one, seven still scored 3/4, eighteen scored 2/4 and two scored 1/4. The total across all cards fell from 160/192 to 108/192, with 65 previously correct answers lost and 13 new hits. No learned checkpoint matched or exceeded its role's second baseline. Aggregate monitoring would have noticed this decline.

**The same retention count can describe different capabilities.** Both arms restored one original card at step two, both in tape. Learned text restored coin/bank. Neutral text restored coat/shirt. Neither survived step three. The other two perfect learned cards at step two were knife/plate, one per role, outside their demonstrated sets. Continuous survival stayed at zero after the first step.

| Tape card | Baseline | Learned 1 | Learned 2 | Learned 3 | Neutral 2 | Removed |
|---|---|---|---|---|---|---|
| coin/bank | NYYN | YYNN | **NYYN** | NNNN | YYYN | NYYN |
| coat/shirt | NYYN | NYNN | NYNY | NYNN | **NYYN** | NYYN |

N denotes No and Y denotes Yes. The order is both keys under the first mapping, then both under its reversal. The final comparison has zero demonstrated cards unique to either arm. Every clean removal answer matched its earlier baseline.

## Limits and formal checks

Both roles extracted 4/6 new rule entries correctly. Asked for the added values with all three skill files present, quotes got 3/6 and tape 2/6. Inclusion did not demonstrate mastery of the added skills. This is a test of access to supplied information under extra context. It does not isolate length, format, position or specific vocabulary, and it does not measure autonomous retrieval or changes to model weights.

[Identity.lean](Identity.lean) proves why constant answers cannot pass a full card, why continuous survival cannot regain a lost member and how item gains can conceal item losses. An additional bound gives a score-only guarantee. With D original perfect cards, N cards in all and H current hits, at least max(0, D + H − 4N) original cards remain perfect. Each missing original costs at least one miss. An explicit two-card example keeps seven of eight answers correct while replacing the only perfect card.

[Replay.lean](Replay.lean) recalculates admission and retention from the coded CSV. Python and Lean agreed on all six gate decisions, both admitted roles, all hit and perfect-card sets, continuous survivors, rule checks and witness identities. Across 2,520 calls and 182,448 model-reported tokens, 2,136 distinct request digests occurred. No repeat gave conflicting labels. This is a same-author check. Independent replication remains open.

The next useful comparison varies one feature at a time, starting with a plain extra line, an empty skill header and a length-matched non-rule prefix. Establish a condition with surviving cards before testing delayed interference again.
