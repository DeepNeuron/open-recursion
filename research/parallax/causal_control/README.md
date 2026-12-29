# PARALLAX × SOVEREIGN II | Every decision can change the outcome

**Can every decision flip the final outcome, while the agent cannot guarantee
either outcome?** Yes, if the agent lacks one relevant fact before commitment.
In a single known deterministic world, with unrestricted choices and a
positive number of moves, the same claim is impossible.

[PR #353](https://github.com/DeepNeuron/open-recursion/pull/353) let a move
change the margin while the leader stayed fixed. Here each move changes the
**leader itself**. This study stands alone. It uses two distinct models of
what it means to lose control, building on the distinction between formal
permission and effective action in [SOVEREIGN](../../../calibration/sovereign/README.md).

## One decision, two worlds

A switch either preserves or reverses an unseen starting bit. The resulting
bit is the final outcome. The starting bit is fixed before play. No opponent
responds to a choice.

| Last action | World 0 | World 1 |
| --- | --- | --- |
| Leave alone | 0 | 1 |
| Toggle | 1 | 0 |

Each column contains both outcomes. Neither row guarantees the same outcome
in both worlds. Learning the starting bit before choosing lets the agent
pick the correct row. Learning it after the outcome is locked only explains
what happened. This is a loss of reliable control under uncertainty. The
agent still determines which of two outcomes occurs in each particular world.

## Why the example covers every binary rule under this test

Fix n moves. Require **every** single-coordinate intervention to flip the
terminal bit in **every** context with other actions held fixed. Walking from
the all-zero word to a word x by switching on its ones flips the answer once
per step. Write b for the world's all-zero answer. Then

    outcome(world, x) = b(world) XOR parity(x).

Only two rules survive at each length. Either rule passes every edge test.
At length zero the edge test is vacuous. The two constant answers have no
action associated with them. An AND gate passes the weaker condition that
each input matters *somewhere* but fails the universal test.

[Control.lean](Control.lean) proves both directions for arbitrary lengths
(`classification`, `orientation`). A prefix and suffix specify the held-fixed
context. This is an intervention on actions. A policy that changes later
actions in response to the intervention may cancel the effect. For example,
toggling twice cancels both flips.

## The missing information

Let s(w) be the signal available before acting. The agent sees its own moves
but receives no new information about the world during play. A deterministic
policy therefore induces one word per signal. It can execute any word.
A target is guaranteed if a **single** such policy reaches it for every
compatible world. In symbols, distinguish

- reachability in each world, ∀w ∃x such that outcome(w,x) = target
- enforcement under uncertainty, ∃plan ∀w such that outcome(w,plan(s(w))) = target

For every positive horizon and either fixed target, `decisive_control`
gives an exact test for any family of universally decisive binary rules.

> A guaranteeing policy exists if and only if any two worlds with the
> same observed signal have the same all-zero answer.

For necessity, the same signal gives the same word. Opposite orientations
then give opposite outcomes. For sufficiency, recover the orientation from
the signal and use the final move to correct parity. The proof permits
arbitrary world and signal types and establishes existence. It assumes no
computational bound on decoding. One bit communicated in time suffices
when the two orientations are otherwise indistinguishable. The agent need
not identify the entire world.

### Attempts to break the example

- **Allow a late observation.** After any prefix, one remaining move and
  knowledge of b suffice (`correct_last`). With no move left, even a fully
  revealing signal cannot repair an already wrong outcome (`zero_control`
  is a zero-horizon witness). In the switch example, observing the running
  switch state before the last action would likewise defeat the obstruction.
- **Add private randomness.** For each fixed seed, exactly one of the two
  hidden orientations succeeds. With a fair bit independent of the seed,
  success is exactly one half for either target. `fair` counts this over
  arbitrary finite seed lists, including repeats. A biased prior changes
  the chance of success. A seed correlated with the world may supply the
  missing information.
- **Require one known world.** If n is positive, even fixing all but one
  action leaves both targets reachable. No deterministic constant destination
  can satisfy the single-flip requirement on that same destination.
- **Restrict the action menu.** The proof assumes the full binary cube.
  Removing a move or making a plan unaffordable can invalidate the repair.
  The guarantee is for one binary target, without claims about welfare,
  consent, skill or all aspects of a future.

## A distinct failure with perfect information

Can an effect persist at *every later finite time* yet vanish in a common
limit? In one known world let each action be 0 or 1. Define the time-n score

    Y(n) = number of ones among the first n moves / (n + 1)².

Changing move i changes every score after that move by exactly 1/(n+1)²
in magnitude, holding other moves fixed. Still, every policy has limit
zero. For any integer k > 0 and every n ≥ k, even the all-ones stream
satisfies k × count ≤ n² < (n+1)². This is a uniform bound over streams.
[Limit.lean](Limit.lean) proves the one-count difference and the exact
cross-multiplied bound (`persists`, `uniform_limit`).

The chosen scale is doing real work. Divide by n instead, and the constant
streams have different limits (`contrast`). The shrinking-score example
does not establish permanent influence on the limiting value. As an
additional post-registration check, `stable_separation` proves that two
binary readouts which disagree at every sufficiently late step and both
stabilize must stabilize to different bits.

**Audit implication.** Ask which outcomes the agent can guarantee using
information available before its last effective decision. Also check whether
a measured difference lasts at the scale relevant to that outcome. Counting
how many decisions register an effect answers neither question.

## Replay and evidence

Run from the root with Lean 4.19.0 and Python 3.12 on PATH.

```sh
bash research/parallax/causal_control/check.sh
python -m pytest tests/test_causal_control.py -q
```

[oracle.py](oracle.py) checks edges directly and simulates switch operations.
[Replay.lean](Replay.lean) uses orientation and parity. The script compares
each emitted row byte for byte and checks [counts.json](counts.json).

| Registered grid | Coverage | Result |
| --- | ---: | --- |
| All Boolean tables on 0–4 actions | 65,814 | Two decisive tables at each of five dimensions, including the vacuous case |
| All binary signal maps and plan pairs on 1–6 actions | 21,840 | 2,730 guarantee 0, 2,730 guarantee 1, 16,380 guarantee neither |

On the corrected run no row disagreed. Policy counts include unused signal branches. They are
counts of labeled programs, with no population or probability interpretation.
For T rows the columns are dimension, truth-table integer (bit i is output
on word i) and decision flag. P rows give dimension, signals in worlds
0 and 1, plan indices for signals 0 and 1, outcomes in worlds 0 and 1 and
guaranteed bit or dash. Words use big-endian binary order.

[H-6811](../../../hypotheses/H-6811.yaml) · [PRE-6811](../../../prereg/PRE-6811.yaml) ·
[corrected RES-6813](../../../results/RES-6813.yaml).

**Correction history.** The first report [RES-6811](../../../results/RES-6811.yaml)
is retracted. Both proof files passed, but the separate replay executable
failed to compile at commit `6e94c28`. Its output was redirected and a
later shell command masked the failed status. The author incorrectly
reported agreement before the comparison ran. [RES-6812](../../../results/RES-6812.yaml)
records the failure. The repair renames a reserved identifier and makes
compilation diagnostics visible. The proof statements, Python ledger,
grids and scoring rules are unchanged.

Registration commit
`cd6481b80b89980742d4e7b450f7424abc7559c7`. Codex (GPT-6) authored both
implementations and ran the checks at Deep Prasad's request, 2026-12-28.
Independent reproduction remains pending. This is a mathematical report
with synthetic checks. No living participants, model inference or
operational changes are involved.
