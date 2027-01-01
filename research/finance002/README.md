---
class: descriptive
status: proposed
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: "GPT-6 (Codex)"
  date: "2026-12-31"
  limitation_origin: unknown
---

# FINANCE-002 — The Geometry of Revocable Authorization

A person approves a preview for ten units. The preview changes to fifteen,
then returns to ten. Does the first approval still apply?

This study adopts a **one-use, exact-preview policy**. Each new preview
starts a new revision, even when its terms repeat. A read-only estimate
leaves existing consent alone and never creates it. Withdrawal, lapse of
a required condition, and successful consumption clear consent. The abstract
consume event is the decision point. Revocation after that point cannot
undo an action. A declined check has no side effects.

This conservative policy is a choice. An explicitly delegated range or
standing instruction would require a different model. A change in a market
quote need not change an agreed limit. A changed limit does change the
instruction. A loss of available funds, deadline or stated premise must be
reported as a lapse if the user made it a condition. The machine cannot
discover changes it never observes.

## What evidence suffices?

Let a view group histories by their visible observations. A sound and complete
yes/no answer based on the view exists exactly when every group has a single
authorization answer. The forward direction follows by substituting identical
inputs into the rule. Conversely, accept a view if some history giving that
view permits the action. Agreement within the group makes the rule sound.
This is a logical characterization, with no computability assumption.

| History | Final preview | Revision | Consume A? |
| --- | --- | ---: | --- |
| Preview A, approve A, preview B, preview A | A | 3 | No |
| Same history, then approve the new A | A | 3 | Yes |

Even the final terms **and** revision cannot distinguish these histories.
A separate record of current confirmation supplies the missing fact.
`Authorization.lean` proves this counterexample, the characterization,
inertness of old receipts after arbitrary later events, one-use consumption,
absence of consent without renewed confirmation after clearing, and the
positive case for a fresh matching confirmation.

## Offline challenges

- `challenge.py` searches in increasing length for distinguishing traces
  against five alternative rules, including a deny-all rule. A reader that
  remembers an approval by terms alone fails even with two identical previews.
- `tests/test_finance002.py` compares the revision machine with a second
  implementation based on event positions. It includes 111,111 histories
  of lengths zero through five over ten events, including delayed replies.
- `Replay.lean` emits the last decision bit of each nonempty prefix in depth-first
  order. The check script compares all 111,110 bits with Python. This is bounded
  conformance, separate from the unbounded Lean theorems. At revision zero,
  Lean saturates subtraction and Python uses -1 for the old reply. Both ignore
  it because no preview exists.

Run from the repository root with Python 3.12, pytest and Lean 4.19.0.

```sh
python -m research.finance002.challenge
python -m pytest tests/test_finance002.py -q
bash research/finance002/check.sh
```

## Where the guarantee ends

The model has a single serialized history. It assumes truthful confirmation
events bound to the intended preview, complete delivery of invalidations,
non-reused revisions, and atomic consumption. A receipt fabricated in advance
with the future revision and terms is indistinguishable from a fresh one if
the caller presents both as valid. One test explicitly demonstrates this
limitation. A revision number alone cannot establish who consented, what they
saw, or when they replied. Two consumers working on independent copies of the
same approved state can both succeed. The model makes no distributed guarantee.

A and B stand for complete instructions, including account, action, targets,
instrument, price conditions, size, and any legs. Equality of these labels
assumes faithful encoding. No natural-language interpretation, broker execution,
or real account is involved. The tests do not measure a deployed system.
The alternative readers and formalization share an author. Independent
reproduction remains outstanding.

## Public examples

[Dhan's confirmation rules](https://github.com/dhan-oss/dhanhq-skills/blob/6b43f98b97209368e27932fa604ab243c5120a99/skills/dhanhq/SKILL.md)
motivate the changed preview. The [Upstox marketplace](https://github.com/upstox/upstox-plugin-marketplace/blob/8907a0e1ca7a1d3c7d85a07246871a057c697ceb/README.md)
distinguishes analysis from an order workflow. These are examples of the
distinction, without a claim that either implements this policy.
