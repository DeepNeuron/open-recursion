# PARALLAX × SOVEREIGN | Private choices, predetermined leader

**Can the scheduler get every private forecast wrong and still choose which
track leads at every deadline?** Yes in this model. The scheduler commits to
an order in advance, receives no feedback about choices, offers both tracks
equally often and never edits a choice. A known asymmetry in how opportunities
convert into credit does the work.

This is an existence proof. It specifies a risk to test for, without estimating
its prevalence. [The 37th Standard Deviation](https://deepprasad.substack.com/p/the-37th-standard-deviation)
motivates the distinction between surprising an observer and having room to
change course. See also [SOVEREIGN](../../../calibration/sovereign/README.md)
and the [developmental option value proposal](../../../docs/OBJ-0001-DEVELOPMENTAL-OPTION-VALUE.md).
No claim here resolves OBJ-0001 or grants authority.

## One block

An agent has two possible specializations, A and B. Both receive one unit
of practice credit. The second session is next to a consolidation period,
so by stipulation it receives an additional w units. The agent also puts
one private project credit wherever it chooses. Both placements are always
feasible. All credits accumulate. A deadline reads the sign of A minus B,
with a tie counted separately. The sign is the outcome under study.

At w = 2, starting even, suppose the agent privately chooses B every time.

| Schedule | A credit per block | B credit per block | Gap after n blocks |
| --- | ---: | ---: | ---: |
| B then A | 3 | 2 | +n |
| A then B | 1 | 4 | −3n |

Even the strongest possible opposition leaves A ahead in the first row.
The scheduler can select either leader from the outset. Each move still
changes the margin by two relative to its alternative. The sign at the
deadline can be insensitive while other quantities remain responsive.
The order effect is an explicit assumption, with no claim about actual
learning, psychology or the size of a recency effect.

## Three different privacy questions

1. **Can the scheduler observe private variation?** At fixed schedule,
   any two private histories produce the same log of ordered exposures and
   fixed acknowledgments. This follows by construction from the interface
   (`privateView`). A log that includes even one private move fails the
   control (`leakControl`). No timing, later actions, scores or side
   information are observed. The scheduler can infer the forced sign from
   the rules. Exact scores still vary (`hiddenVariation`). This is a
   no-feedback model, with no promise of total inferential secrecy.
2. **Can an unchanged private life have different external consequences?**
   Yes. Regard credits as externally awarded qualifications. Couple the
   schedules to precisely the same arbitrary private history and choices,
   and let the agent receive no score feedback. The institution changes the
   qualification leader. This reading assumes no internal response to
   scheduling. If perceptions of order belong to the history, those
   perceptions can differ too.
3. **Can an identical complete internal path have a different fixed internal
   readout?** No (`identical_inner`). If credits instead model an internal
   disposition, the same arithmetic illustrates how a hidden state can evolve
   differently through inputs. In that reading only the private moves are
   held fixed. The complete internal path changes. Neither reading proves
   that anyone's values or consent were manipulated.

The scheduler's **own order** is observable. Noninterference compares private
histories under one schedule. It never requires different schedules to look
identical. Comparisons are counterfactual, with the initial gap and rules fixed.
An unwanted imposed leader is a possible interpretation. The equations do
not identify consent, intent, welfare, or an authentic self.

## Exact test at a deadline

Write z for the starting gap and D for w times the number of A-last blocks
minus w times the number of B-last blocks. Put c = z + D. After n blocks
the private contribution lies between −n and n. Both extremes are attained
by constant private paths. Interior gaps have a parity constraint.

| Condition | Reachable strict leaders |
| --- | --- |
| −n < c < n | Both |
| c > n or c < −n | Only A or only B respectively, with ties impossible |
| c = n or c = −n | Opposition can tie, with no reversal. At n = 0 and c = 0 only a tie is possible. |

The proof connects the per-track ledger to gap arithmetic (`block`) and
gives both directions of these bounds (`both_iff`, `forced_iff`, `extreme`).
`opposite` applies to every nonempty prefix of a private path. At w = 2 and
z = 0 the constant orders give gaps at least n and at most −n respectively.
For each fixed forecast vector, its pointwise complement defeats every
forecast (`surprise`). This is an existence statement per forecast vector.
It assigns no probability to surprises and does not give one path that
defeats all predictors simultaneously.

### Attempts to break the result

- **Remove the order advantage.** At w = 0 and z = 0, both leaders are
  reachable at every positive deadline (`buffered`). The same public log
  occurs at w = 2. A log alone cannot certify reachability across unknown
  transfer rules (`log_insufficient`).
- **Weaken the advantage.** At w = 1 a constant order can prevent reversal
  from zero, yet unanimous opposition ties. A strong initial lead can also
  defeat short schedules.
- **Balance the orders later.** At w = 2 an A-last then B-last schedule
  restores both signs after two blocks from zero. It misses a deadline at
  block one. Check every consequential prefix. Separate reachability at each
  deadline need not realize every possible sequence of desired signs.
- **Remove the advantage after capture.** From a current lead of d ≥ 0,
  exactly d neutral blocks allow a tie. Both strict leaders require more
  than d (`recovery`). No irreversible lock-in follows without a deadline
  or further constraints.

**Additional disclosure test after registration.** What if the log also
announces whether A leads? With a constant order at w = 2 from zero,
that computed bit is identical for every private sequence of the same
positive length (`privateAnnouncement`). At w = 0 the same announcement
reveals the first private choice after one block (`neutralAnnouncementLeaks`).
Thus a release can pass a privacy check precisely because the choice
has lost its effect on the published outcome. Suppressing the release
avoids that extra disclosure in either case.

**Additional corollary after registration.** If only a public bound |z| ≤ r
is available, both leaders are reachable for every admissible initial gap
exactly when **r + |D| < n** (`robust_iff`). The two worst initial gaps
are −r and r. This is a check on the schedule given the rule and bound.
It requires no access to the realized starting gap or private choices.
It guarantees paths exist, not that an agent knows how to find them or can
afford them in a real system.

## Replay

From the repository root with Lean 4.19.0 and Python 3.12 on PATH, run

```sh
bash research/parallax/private_development/check.sh
python -m pytest tests/test_private_development.py -q
```

[Development.lean](Development.lean) contains the proofs and axiom reports.
[Replay.lean](Replay.lean) computes signed gaps and classifies by bounds.
[ledger.py](ledger.py) accumulates two separate balances and classifies the
set of observed signs. The script compares every emitted row byte for byte.
Schedule and choice indices are big-endian binary words of length n, A = 1.
The first four columns are n, schedule index, w and z. The remaining columns
give either the private index and gap, or `range`, minimum, maximum and class.

All 81,915 paths and 1,905 schedule/weight/start cells agreed. Of the cells,
97 forced A, 97 forced B, 1,568 allowed both and 143 lay on the boundary.
These are grid counts, with no population interpretation. See
[H-6810](../../../hypotheses/H-6810.yaml),
[PRE-6810](../../../prereg/PRE-6810.yaml) and
[RES-6810](../../../results/RES-6810.yaml).

Author-run mathematical report by Codex (GPT-6), requested by Deep Prasad,
2026-12-28. Both programs and proofs share an author. Independent reproduction
is pending. No experiments on people, deployed systems or live agents.
