---
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: '2026-12-30'
  limitation_origin: unknown
---

# The Geometry of Experimental Sovereignty

Can we prove that the intervention we asked for actually reached the apparatus?

[Epistemic Intervention](../epistemic_intervention/) (#423) assumed control of
the input. Suppose A and B are physically separate. A delivery mechanism
that pulses both whenever either is requested produces exactly the outputs
of a shared OR latch. Every downstream reader can be honest. Even adaptive
rerouting preserves the illusion, since the substitution happens before routing.

**Check the input before the apparatus combines the signals.** For a known
command and at least one possible bad delivery, control in the model below is
possible exactly when the sensor distinguishes the requested input from every
alternative. It can confuse two incorrect inputs. It can even lie a bounded
number of times.

Open [explorer.html](explorer.html) locally. Choose **After OR**, substitute
01 for 10 and keep answering truthfully. Then repeat at **Input latch**.
The right panel tracks every possible input given the controller's reports.
The controller always assumes the input sensor, deliberately exposing the
failure when that assumption is broken.

## What counts as control?

A write replaces a persistent input, even if it was already correct.
Up to **d** writes may set arbitrary states. A separate read leaves the
state unchanged. Up to **r** reads may report arbitrary values. Both limits
are known, global within a run and may be spent in coordination. Write
acknowledgments can always lie. The controller knows the target reading.
Each operation terminates. Strategies are finite deterministic decision trees.

| Question | Exact condition |
|---|---|
| Known good command, initial state off target, guarantee the target at termination | d = 0 or the target has a unique sensor reading |
| Fixed unknown command map, find a nominal command and end on target, or certify no such command | The target has a unique sensor reading, even if d = r = 0 |
| Solve the second task for every requested state | The sensor is injective |
| Only a write with a bundled report, one bad write and one false report allowed | Impossible from an incorrect initial state |

The first row uses one command. The next two require one strategy per
target valid for **all** nominal maps over a complete finite nonempty menu.
The model allows unreachable targets. A command's nominal effect is its
fixed result without a delivery fault. These guarantees concern the state
at handoff. They say nothing about the integrity of every past trial,
the next delivery, persistence after handoff or unrestricted interference.

### Why the impossibilities hold

* A last write can put the wrong input in the latch. If that state shares
  the target's reading, every later observation can be honest and still
  look identical. A constant receipt is enough.
* If every new measurement also rewrites the input, take the path on
  which all reports are positive. Fail only the last write and lie only
  on that report. Every finite retry strategy has the same problem.
* With unknown commands, compare a machine whose every command yields
  the target to one whose every command yields its indistinguishable
  alternative. Both can obey their specifications perfectly. The first
  requires a witness and the second requires an absence verdict.

### A lucky hit is insufficient

For an unknown map, try each command. Poll the latched input until either
answer has r+1 votes. This certifies one physical outcome. Repeat that command
until d+1 outcomes are hits or d+1 are misses. Hits certify that the command
nominally works and that its **last** delivery hit. Misses rule out the command.
A jammed command that accidentally succeeds once therefore cannot qualify
with d = 1. Exhausting the menu certifies nominal absence even if an accident
briefly reached the target.

This costs at most (2d+1)(2r+2) operations per command by counting the two
races. Lean proves correctness of this construction. We claim no cost optimum
for learning. Two distinct settings certified on the same fixed map require
distinct nominal commands. A single hit alone cannot establish such a contrast.

## Exact price with a known command

Here a read is a Boolean test of target membership. Count one action per
write or read. Start off target and minimize the worst case.

| Write constraint | Minimum actions when d > 0 | d = 2, r = 2 |
|---|---:|---:|
| Unrestricted | 2(d+r)+1 | 9 |
| At most d+1 writes, the minimum feasible cap | d(r+2)+r+1 | 11 |

When d = 0 a single write suffices. For d > 0 the additional cost of
conserving writes is (d−1)r. At d = r = 2 the independent finite search
also finds **10** actions for a four-write cap. The two endpoints have
general Lean proofs. The intermediate point is a finite computation.

**Fewest actions.** Write once. Start a counter at d+r and a lead at zero.
On yes, lower the counter and increase the lead. On no, decrease a positive
lead. A no at zero lead consumes one counter unit and triggers a fresh write.
Stop at zero counter, completing any pending write first. A trial that ends
with y yes and y+1 no spent at least y+1 faults, either a failed write plus
y lies or a successful write plus y+1 lies. The proof tracks the unspent
faults in both possible states. Its lower bound keeps paired executions
alive with different remaining budgets, including a successful write that
retains the ability to spoil a retry.

**Fewest writes.** Wait for r+1 yes or r+1 no per trial. Only a proved
failure permits a retry. After d proved failures the last write needs no
inspection. Across trials at most r readings oppose the true state.
For the lower bound, while a successful write with all delivery faults still
available remains possible, a premature retry can exhaust the write cap.
Truthful negative readings can force the wait on each failed trial.

## Proofs and checks

* [Model](Model.lean), [Lower](Lower.lean), [Adaptive](Adaptive.lean) and
  [Scarce](Scarce.lean) prove the minimum writes and both action optima
  for all natural budgets. Depth counts every branch. The capped tree trims
  infeasible tails with a safety proof. Arbitrary receipts cannot improve a
  worst-case bound because a constant transcript is permitted.
* [Boundary](Boundary.lean) connects the binary policy to physical states,
  permits branching on receipts and proves the known-command equivalence.
  [Calibration](Calibration.lean) and [Limits](Limits.lean) prove the uniform
  discovery equivalences and the bundled-report impossibility.
* [Policy tests](../../tests/test_experimental_sovereignty.py) independently
  search sets of possible physical worlds for d,r from 0 through 3. A second
  harness branches on every permitted delivery and reading at runtime through
  d,r = 4, covering 10,804 fast and 42,254 write-conserving paths.
* [Calibration tests](../../tests/test_sovereignty_calibration.py) exercise all
  27 three-command maps on three states, all targets and 63,504 total padded
  schedules at d = r = 1. Faults after stopping and repeated prefixes are
  included in this count. A separate test uses #423's adaptive planner with
  six possible imitated pairs, four faulty reader locations and sixteen
  four-round flip schedules. In all 384 unprotected schedules the planner
  reports the imitated link. With an input check, a first-write substitution
  attempt and an inverted first read **per probe**, all 384 separate and
  384 genuinely coupled cases are identified correctly. The protected
  experiment assumes a retry can restore delivery. It cannot fix a permanent
  rewrite. The downstream reader model is separate from the input fault limits.

From the repository root with Lean 4.19.0 (Std) and Python 3.12 with pytest run

```sh
sh calibration/experimental_sovereignty/verify.sh
python -m pytest -q tests/test_experimental_sovereignty.py tests/test_sovereignty_calibration.py
```

This is synthetic calibration. The independent checks use different algorithms
by the same author. The Python, HTML, physical assumptions and integration with
the prior planner are outside the Lean proof. A real experiment must justify
its fault limits, sensor placement and stability independently. In particular,
reading a delivery receipt twice does not supply a separate input sensor.
