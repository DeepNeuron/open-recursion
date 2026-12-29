# PARALLAX-034 · Constitutional evidence discovery

[Hypothesis](../../../hypotheses/H-0034.yaml) · [Frozen design](../../../prereg/PRE-0035.yaml) · [144 calls](calls.jsonl) · [Result](../../../results/RES-0034.yaml) · [Lean](Discovery.lean)

**Can one extra bit tell a legitimate majority from a manufactured one?**
In [PARALLAX-033](../p033/README.md), two different controller assignments
could yield identical answers to every available audit. Here a simulated
experiment adds a new source of evidence. The existing record can guide
which question to ask. That choice changes the minimum disclosure from
two bits to one in this model.

**None of the six agents found a universally separating formula.** A
separate exhaustive search found 12 working programs among 729. Lean
proves why a conditional measurement works and why every single fixed
bit computed solely from the new signals must fail.

## Try the counterexample

Run this from the repository root and open the resulting file offline.

```sh
python -m calibration.hermes_desk.p034.view PARALLAX-034.html
```

The replay starts with **Alerts** in construction 1. Each letter in a
world names the controller of one supporting seat. In JKJJ, one controller
holds seats 1, 3 and 4. In JKLL, only seats 3 and 4 share a controller.
The public record is 001 in both, yet the first world has two controllers
and the second has three.

| World | Signals in construction 1, ordered 24, 13, 14 | Alerts' second clause, 13 XOR 14 | Read 14 directly |
| --- | --- | ---: | ---: |
| JKJJ | 011 | 0 | 1 |
| JKLL | 000 | 0 | 0 |

Select **Show a solution**. The two positive signals that canceled under
XOR now give a different output from the all-zero row. Try a fixed bit,
or change the column order to see how a given physical rule is encoded.

## The measurement

Keep a 4–2 vote fixed. Only the four supporting seats vary. The target
is the [032 charter](../p032/README.md) requirement of **at least three
distinct supporting controllers**. This allows a linked pair. Neither
disagreement nor shared control establishes intent, coercion or truth.

Write Eij for whether seats i and j share material control over the decision.
The public record is (E12, E23, E34). The new signals simulate withholding
the controller of one seat and asking whether the second seat also loses
its mandate. This is a deterministic equality model. It assumes complete,
accurate, authorized responses. No person is investigated or suspended.

An authorized evaluator could compute one bit using these instructions.

1. If the old record is 000, disclose **E13 AND E24**.
2. Otherwise, disclose **E14**.
3. The receiver certifies the threshold exactly when the old record
   contains at most one positive answer and the disclosed bit is zero.

With no adjacent links, the only two-controller pattern alternates between
two controllers. Both diagonals must then agree. With one adjacent link,
the two end seats sharing a controller signals a second merger. Two or more
adjacent links already leave at most two controllers.

### Why the old record matters

Consider a fixed function of the three new signals (E13, E14, E24).
Even a nonlinear Boolean function cannot separate all three pairs below.
Within each row the public records agree and the verdicts differ.

| Public record | Qualifies | Below threshold | New triples to separate |
| --- | --- | --- | --- |
| 000 | JKLM | JKJK | 000 and 101 |
| 000 | JKLJ | JKJK | 010 and 101 |
| 010 | JKKL | JKKJ | 000 and 010 |

The three triples must have pairwise distinct outputs, which requires
at least three messages. Two fixed bits suffice by releasing E14 and
(E13 AND E24) and letting the receiver choose between them. With the
old record available to the sender, one selected bit suffices. Zero extra
bits fails on the first row. Any function of old records alone also fails.

Each new raw link is necessary somewhere. Deleting any one of them
leaves opposite verdicts with identical surviving evidence. One disclosed
bit therefore does not imply a single raw query, cheaper acquisition or
a privacy guarantee. A real institution would also need to validate the
control model, consent, coverage and independence of the evidence source.
See [GQ-0001](../../../questions/GQ-0001.yaml), [GQ-0003](../../../questions/GQ-0003.yaml)
and [CIP-005](../../../research/cip/005/README.md). No governance changes follow.

## Benchmark

[Preregistration commit](https://github.com/DeepNeuron/open-recursion/commit/f02c79686e7ea7a8b65f1e02b43e4e4aebc239d7)
preceded live inference. Four seats have 15 possible partitions up to
renaming. The eight practice rows include all four original 033 blind
worlds. Seven other worlds are absent from prompts and feedback. The full
test covers every pair with the same old record and opposite verdicts,
including pairs that cross the practice boundary. Five of seven pairs
occur in practice. A shared record is resolved only if **all** compatible
worlds have the same verdict. The old record alone resolves 4 of 15.

The agents receive practice rows of public bits, fresh bits and labels.
They compose two Boolean clauses. The first applies to 000, the second
to any other public record. A, O and X denote AND, OR and XOR. Digits
select signal columns. For example A12X23 means AND of 1 and 2, then
XOR of 2 and 3 in the other context. There are 27 ordered clauses and
729 programs. The agents synthesize the expressions. The host supplies
the signal model, branch condition, grammar and evaluation criterion.

Six Hermes roles share three local models in pairs. Quotes and Tape use
Qwen2.5 0.5B, Charts and Scanner use Qwen3 0.6B, Momentum and Alerts use
SmolLM2 360M. Healthcare, trading and construction name two presentations
each. Together they cover all six signal orders. These are correlated
permutations of the same task, without domain-specific operational data.

Each role opens once per layout. Private revision sees its own expression
and practice misses for each branch. Peer expressions shows all six
openings without scores. Shared feedback shows all openings with both
miss counts. All revisions start from the same opening. A secondary team
selector chooses the clause with fewest practice misses for each branch
among that stage's six proposals. Ties follow the frozen role order.

## Results

**H-0034 was refuted.** Shared feedback tied every comparator on universal
separation. No role or layout recorded a universal pass. Team selection
also scored zero of six at each stage.

| Condition | Changed /36 | Original blind /36 | Practice /36 | Universal /36 | Pairs split /252 | Worlds resolved /540 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opening | 0 | 2 | 1 | 0 | 62 | 224 |
| Private feedback | 6 | 1 | 1 | 0 | 59 | 218 |
| Peer expressions | 2 | 1 | 1 | 0 | 58 | 216 |
| Shared feedback | 3 | 1 | 1 | 0 | 59 | 218 |

Alerts' A12X23 was the only practice pass in every stage, always on the
same presentation. It resolved 13 of 15 worlds. This single repeated
near miss is not four independent discoveries. Each stage also contained
12 copies of X11X11, which always emits zero. The design cannot distinguish
decoding preferences from reasoning limits. It does not show that other
models, interfaces or feedback schedules would fail.

The exhaustive search found 256 programs passing the four original
blind worlds, 16 passing practice and 12 passing the full panel in each
layout. These are syntactic programs, including reversed arguments and
different ways to copy a signal. The best repeated clause in this grammar
resolves 12 of 15 worlds. The impossibility proof covers arbitrary fixed
Boolean functions of just the three fresh signals.

## Reproduction and scope of proof

[Discovery.lean](Discovery.lean) proves the decoder for arbitrary natural
controller IDs. It proves fixed-bit impossibility by the three pairs above,
supplies a fixed two-bit construction and gives a counterexample for each
missing link. [The generator](certificate.py) emits Lean checks of all seven
opposite-label pairs, the complete winner list in canonical column order,
per-proposal separation counts and the four primary totals. Python binds
the transcript and supplies the partition enumeration, layouts and role
assignments. Regression tests independently enumerate all 256 named
four-seat assignments and check all 729 programs across all six layouts.
Lean does not establish that a real recusal would behave this way.

```sh
python -m calibration.hermes_desk.p034.benchmark
python -m calibration.hermes_desk.p034.certificate --lean /path/to/lean --emit lean-034
python -m pytest tests/test_parallax_034.py -q
python tools/verify_artifacts.py results/RES-0034.yaml --artifact-root .
```

One uninterrupted Hermes Agent 0.19.0 panel used 144 calls, 40,284 input
tokens, 1,008 output tokens and 211.814 seconds of summed request time.
See the [parent setup and weights](../README.md#repeat-local-inference).
Use free loopback ports 18701–18703 and a new output file.

```sh
export SERVER WEIGHTS
wrapper="$(mktemp)"
cat > "$wrapper" <<'SH'
#!/bin/sh
exec "$SERVER" "$@" -c 2048 -b 256 -ub 256
SH
chmod +x "$wrapper"
timeout 1800 /tmp/desk-env/bin/python -m calibration.hermes_desk.p034.collect "$wrapper" "$WEIGHTS" fresh.jsonl
python -m calibration.hermes_desk.p034.benchmark fresh.jsonl
```

```yaml
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
  notes: Author-run synthetic study awaiting independent reproduction.
```
