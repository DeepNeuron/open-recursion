# Application checks

These are exploratory, authored by Codex (GPT-6) at Deep Prasad's request.
They are narrow reproducible checks of a proposed interface, methods or
fixtures. No project is certified by the memory theorem. No upstream code
is vendored. Do not run the optional probes on untrusted substitute sources.

## OpenRA · match endpoints

[PR 22816](https://github.com/OpenRA/OpenRA/pull/22816) at
`2c7df7c73089a676d5ced3cc2d042c2568afdc54` adds version 1 headless reports.
Run the following from the parent of this directory with tab-indented
reports produced by that writer.

```sh
python openra.py run1.yaml run2.yaml
python openra.py run1.yaml replay.yaml --playback
```

Exit 0 means matching compared fields, 1 lists different paths, and 2 means
inconclusive or invalid input. Match the engine, mod, map, seed, language,
difficulty, simulation cut, final hash, game-over flag and player/objective
records. Ignore performance, file paths and the sync watermark as identity.
Playback mode allows MaxTicks → ReplayFinished only at matching tick and
net frame and requires a positive playback watermark. Real replays can stop
at a different cut. Align them before interpreting a difference.

Two traps motivate the tool. The writer's SafeSyncHash returns zero if the
world is missing or hashing throws. A real zero is therefore ambiguous.
LastVerifiedSyncFrame takes the maximum matching frame, so a positive
value alone says nothing about gaps or independent origin. An identical
endpoint does not establish identical intermediate events. For that test,
capture ordered frame numbers and per-source sync evidence at each frame.
Only synthetic report tests have run. The comparator supports the writer's
simple scalar subset, not general MiniYaml. No OpenRA game was executed.

## Optional source probes

[sources.txt](sources.txt) gives Git blob IDs, local names and pinned
GitHub paths. From this directory, use a separate temporary input folder.
The script verifies local copies and fetches missing ones. The author used
the GitHub connector for source acquisition and verified all ten blobs
with the same script. The network fallback was not exercised. These
scripts execute selected upstream source, outside the default CI path.

```sh
d=$(mktemp -d)
bash inputs.sh "$d"
node twenty.mjs "$d/before.ts" "$d/after.ts"
php mautic.php "$d/EventLogger.php"
python games.py "$d"
python gym.py
node edges.mjs "$d"
python paired.py "$d"
```

Tested with Node 24.24, PHP 8.3 via @php-wasm/node and universal 3.1.73
(the runner substituted the input path for argv[1]), Godot 4.8 headless,
Python 3.12, Gymnasium 1.4, NumPy and SciPy. Native PHP CLI is the
equivalent invocation. Node emitted an experimental type-stripping warning.
The Godot harness uses a logger stub and extracted equality methods with
strict number comparison and an unused matcher stub. A harness indentation
error was corrected before obtaining results. The PHP runtime required an
explicit process ID and exit in the host harness.

### Delegation and partial failure

- [Twenty 34556](https://github.com/twentyhq/twenty/issues/34556).
  The issue author supplied the race and proposed patch. We ran the two
  pinned execute closures with a gated start and in-memory jobs. The original
  accepted two starts. Reserving before await allowed only one and a true
  pre-enqueue failure allowed a retry. With a synthetic commit followed by
  a rejected promise, the patch cleared the slot and accepted a new job
  while the first remained queued. The runner awaits messageQueueService.add
  and delegation generates a new run ID. We did not establish that the
  deployed adapter can reject after committing. Test that boundary before
  relying on release-on-error. Distinguish definite failure from unknown
  outcome and reconcile by a stable request ID if needed. No live queue.
- [Mautic 18851](https://github.com/mautic/mautic/pull/18851).
  The actual proposed EventLogger.persistDecisionLogs passed 80 cases,
  including repeated controls, over 1, 3, 19, 20, 21, 40 and 41 contacts,
  transient and persistent failures, mixed failures and total contention.
  The checks compare saved IDs, remaining contacts, summary IDs, attempt
  counts and logged failures. The 20-row threshold triggers an internal
  flush. Collections, contacts, repository, exceptions and services are
  doubles. This supplies no evidence of actual delivery, database rollback
  behavior or recovery after a process dies between persistence and action.
  A discriminating integration test would kill the worker in that interval
  and compare durable effect receipts with the surviving log.

### Games and evaluation

- [GUT 860](https://github.com/bitwes/Gut/issues/860).
  From a physics-frame callback, four chained waits each for 1, 2 and 4
  frames advanced 2, 3 and 5 physics counters per wait. Four raw waits
  advanced four. The awaiter uses a strict greater-than threshold. Check
  first entry from idle and callback entry separately before changing it.
- [GdUnit4 1557](https://github.com/godot-gdunit-labs/gdUnit4/issues/1557).
  One equal nested object passed and two failed at the issue revision.
  There is also an opposite-direction control. Compare [x,x] to [y,z]
  with values [1,1] and [1,2]. It returned true. A fresh second left
  object returned false. The visited test accepts a previously seen
  object on either side. Compare ordered pairs for recursion and test
  sibling traversal independently of cycle handling.
- [Gymnasium 1946](https://github.com/Farama-Foundation/Gymnasium/issues/1946).
  The actual CartPole wrappers reported 4, 9, 14 when statistics wrapped
  Autoreset and 4, 4, 4 in the reverse order. A reset step is not an action
  in the new episode.
- [Phaser 7478](https://github.com/phaserjs/phaser/pull/7478).
  The PR helper passed 48 checks on synthetic edges, including exact epsilon,
  both signs, both axes, circles and custom separation. The probe omits
  the full collision loop.
- [MLflow paired comparison](https://github.com/mlflow/mlflow/blob/4a97756367c1ae2fb0158269e3ec0b4f8d4c58ac/mlflow/genai/evaluation/comparison/comparison.py).
  The paired loop skips absent means. On ten complete binary improvements
  the extracted statistical path gave a mean change of +1 and exact
  McNemar p = 0.001953125. Suppose eleven more baseline passes lack a
  candidate value. Their individual contributions lie in [−1,0]. The
  full 21-row mean can then range from −1/21 to +10/21. This is a
  missing-data sensitivity example. The probe supplies the complete
  subset directly and substitutes a results container. It does not run
  tracking, matching or an entire MLflow evaluation.

### Sales automation

- [Activepieces 18462](https://github.com/activepieces/activepieces/issues/18462).
  The pinned toRecord produces identical records for two equal keys
  and the single last row. Reversing the two rows changes the result.
  If repeats are valid, preserve a list of pairs through serialization.
- [Frappe CRM 3929](https://github.com/frappe/crm/issues/3929).
  The current reference builders serialized a disabled lead-triggered draft
  with a CRM Task destination and a lead-name interpolation. The trigger
  supplies input values while the task owns destination keys. Only the
  builder functions ran, with JSON serialization substituted for frappe.as_json.
  The issue's older UI and server behavior remain unverified.
