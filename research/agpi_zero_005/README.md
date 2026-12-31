# AGPI-Zero 005 · The Geometry of Epistemic Responsibility

[004](https://github.com/DeepNeuron/open-recursion/pull/419) could prove that at least one reply was false while leaving every individual reply open to doubt. **What can we keep, and what must we remember even if no answer survives?**

005 keeps two things separately. A short working answer contains only the bits justified by every possible explanation. An append-only case history records the questions, replies, derivation, discarded possibilities and later conditional corrections. The original record stays readable after a correction.

[Hypothesis](../../hypotheses/H-8458.yaml) · [Preregistration](../../prereg/PRE-8458.yaml) · [Result and hashes](../../results/RES-8458.yaml) · [Example history](example.jsonl)

## Replay a case

Read strings in time order, lowest bit first. The teacher answers whether each proposed prefix matches one fixed hidden word. A 1 means yes. A 0 flips the proposed bit. The last two replies check the whole draft.

| Step | Question | Reply | Consequence |
| ---: | --- | --- | --- |
| 1–3 | 0, 00, 000 | Yes to each | Keep 000 |
| 4 | 0000 | No | Flip the last bit to get 0001 |
| 5 | 0001 | Yes | First check approves |
| 6 | 0001 | No | Second check denies |

**What was wrong at the time?** The claim that all replies were true. Honest data would force the draft to be right, but a check denies it. This conclusion needs no error cap. No particular reply is yet proven false.

**What survives assuming at most two errors?** The prefix 00. All of 0000, 0001, 0010 and 0011 are possible. With a later reference of 0000, replies 4 and 5 are false and draft bit 4 is wrong, conditional on that reference. With 0001, only reply 6 is false. Reversing the two checks leaves the same draft and prefix yet changes the 0000 diagnosis to replies 4 and 6. Saving just the answer loses the explanation.

### Local notebook

Use Python 3.12 on macOS or Linux. From this directory, run these in the same shell. Keep the latest printed receipt separately to reopen later. Each command runs in a new process.

```sh
case_dir=$(mktemp -d)
book="$case_dir/case.jsonl"
head1=$(python3 memory.py record "$book" 'Synthetic classroom A' 0000 111010)
python3 memory.py status "$book" "$head1"
head2=$(python3 memory.py review "$book" "$head1" 'Later simulator disclosure' 0000)
echo "$head2"
python3 memory.py recall "$book" "$head2"
```

- [memory.py](memory.py) writes one observation per file and appends labelled reviews. The observation includes guesses, each proposed prefix, the keep or flip operation, the costs ruling out earlier disagreements, the checks, the refuted claim and its reason. Each review identifies false replies by original step, the expected answer, the reference prefix and the draft bits it refutes.
- `recall` checks the receipt and recomputes the records. `status` gives a compact view. If references disagree or one would exceed the budget, the view suspends reuse of all bits pending review. This conservative policy is an implementation choice. A reference is a new assumption and never silently becomes ground truth.
- Use one case per dialogue. The receipt is the SHA-256 of the complete file. Changes and truncation are detectable relative to a separately retained current receipt. Replacing both the file and receipt defeats this check. There is no signature, remote backup, provenance authentication or protection from deletion. Interrupted writes may need recovery from a copy. Use synthetic or public inputs.

## Why the retained set is exact

Take the observed questions as fixed. Every word of the given positive width is admissible before seeing replies. The draft costs one false reply per final denial, hence at most two. For another word, let j be its first difference from the draft.

1. Every earlier data answer is correct, and answer j is wrong.
2. Every subsequent question includes the wrong prefix, so its truthful answer must be no, whatever the remaining bits are.
3. The exact error count is **one plus the number of yes replies strictly after j**, including both checks.

The cost can only fall as j moves later. Keep all bits before the earliest affordable difference. If none is affordable keep the entire draft. Every completion of the kept prefix is feasible, including the draft itself. Every word outside it is excluded. Even a proposed relationship between withheld bits must hold for all completions to be justified.

[Responsibility.lean](Responsibility.lean) imports 004's actual error semantics. `exactSet` proves both directions at arbitrary width. `explains` matches per-reply error marks to the total. `appendPreserves` shows that adding reviews to a fixed observation preserves earlier diagnoses as a prefix. `lostHistory` verifies the paired example. Lean models the observations and reviews. The file implementation and receipt handling have separate tests.

## Replay results

The only archived data are [152 public 002 rows](../agpi_zero_002/frozen.csv), including duplicates and controls, with 107 distinct tables. [experiment.py](experiment.py) reuses the 004 simulator and passes only guesses and replies to the rule. The scorer later uses the true word as a conditional reference. It recovered every injected set of reply locations.

| Inversions | Cases | Kept bits | Wrong kept bits | Wrong bits if the full draft survived | Cases retaining zero bits |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 0 | 152 | 4,864 | 0 | 0 | 0 |
| 1 | 5,168 | 74,406 | 0 | 50,711 | 492 |
| 2 | 85,272 | 830,298 | 0 | 1,124,369 | 9,844 |

Among 90,440 flagged cases, discarding everything keeps zero bits. Keeping the draft retains 1,175,080 wrong bits. The exact rule retains 904,704 bits with zero errors under the assumptions. These are repeated decisions across deterministic scenarios. The 63,665 flagged cases after deduplication retain 636,864 bits. [report.json](report.json) includes both distributions and the negative control.

**When the assumption fails.** Invert 32, 33 and 34 on the exact table. The full draft is retained and its last bit is wrong. A correct later reference exposes all three false replies. Without that additional evidence the dialogue is consistent with an honest teacher in another world. A wrong reference can itself give a wrong diagnosis.

### Verify

From the repository root with Lean 4.19.0 on PATH, run

```sh
bash research/agpi_zero_005/check.sh
python -m pytest tests/test_agpi_zero_005.py -q
```

The script rebuilds the report and example byte for byte. [independent.py](independent.py) computes false replies directly from each question and every candidate word at widths 1–5, then compares against the shortcut on 5,456 dialogues and 149,792 word comparisons. [Tests](../../tests/test_agpi_zero_005.py) cover fresh processes, contradictory disclosures, invalid inputs, stale receipts, edited and truncated histories and the three-error control.

All checks share an author. External reproduction remains open. This is an offline record of an explicit algorithm's observable decisions. The network was frozen throughout. No training, self-modification or learned memory is claimed.
