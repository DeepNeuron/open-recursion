# HEPHAESTUS-003 · The Geometry of Imperfect Instruments

**Can a new measurement still win when its own gates cause errors?** Yes under two precise conditions below. There is also a failure that no decoder can fix.

| Fault assumption | Best fixed raw reads | Six-gate design |
|---|---:|---:|
| One silent target or read flip | 25 units, zero errors | **13 units, zero errors** |
| One gate may flip either or both wires, or one read may flip | 25 units, zero errors | Impossible to guarantee success with any nonempty circuit in this menu |
| Independent gate failures at 0.1% and independent reads flipped at 1% | 0.2004075% error at cost 25 | **0.1357527% error at cost 13** |

The first two rows are worst-case guarantees. The last row compares average error at equal prior probabilities. The new design saves 48% of the synthetic read-and-gate cost, and reduces average error by 32.26% relative to the best all-raw decoder in the last row. No hardware was operated.

[Registration](../../prereg/PRE-9403.yaml) · [Result](../../results/RES-9403.yaml) · [Exact report](report.json) · [Replay](check.sh)

## The instrument

Keep the [002 preparation, cost and gate menu](../hephaestus002/README.md). A is a single X fault and B a pair of X faults, independent of the uniform encoded-zero word. Bit zero is site 1. The original three-bit syndrome s is perfect, free, and fixed before the instrument acts. The seven read prices are 2, 3, 6, 2, 5, 4, 3. Each directed CNOT costs 1. No spare wires, retries, adaptive gate choices or intermediate measurements. The shot is consumed. Here errors are silent, unlike the flagged erasures in 002.

The [synthesizer](instrument.py) enumerates minimum-weight separating parity masks containing each of the three cheapest output sites. It tries two ascending controls per output and verifies the resulting circuit, including any reuse of a changed wire. Candidate six succeeds. This search family is restricted. The lower bound applies to arbitrary fixed CNOT sequences under the stated model.

| Apply in order | Read | Parity of original sites |
|---|---|---|
| 2→1, 3→1 | 1 | 1, 2, 3 |
| 4→2, 6→2 | 2 | 2, 4, 6 |
| 3→4, 7→4 | 4 | 3, 4, 7 |

Read all three after the circuit. Toggle each vote when its original triple contains s. Take the majority, 0 for A and 1 for B. Every bit used as a control has finished that job before it is changed. Consequently a target flip costs one vote. A control flip need not have that property.

## T · Exact correction at cost 13

Allow no fault, one retained read flip or a flip of one target immediately after its CNOT. The instrument works on all 224 injections with multiplicity and all ten possibilities including the clean case. The following proof covers arbitrary classical decoders.

1. **Distance.** Equal-syndrome observations of opposite classes require at least three differing retained bits before instrument faults. At distance two or less they can be made identical using at most one read flip per world. The input differences include all seven Fano lines. Each is a triple of sites with XOR zero. Every site belongs to three lines. With no gates, omitting any site reduces some line's distance to at most two. All seven raw reads suffice and cost 25.
2. **Three detectors.** The clean differences on the detectors must all be 111. Each detector therefore pulls back to a separating parity of weight at least three by the [002 catalogue](../hephaestus002/Invention.lean). A single target fault affecting two or three votes collides with a read flip or a clean record in the opposing world. Hence each gate target occurs in at most one of the three backwards decoder masks at that step. Reversing one gate adds at most one to total mask weight. Getting from weight 3 to at least 9 takes six gates. The three reads cost at least 7.
3. **Four detectors.** Count, for each retained output, how many of the seven line differences flip that output. Initially each score is 3. At the end the sum is at least 21 by distance. Floor every individual score at 3. A forward CNOT changes at most one score and can increase this potential by at most 4. Thus 12 + 4g ≥ 21 and at least three gates are needed, on top of at least 10 read units.
4. **Other sizes.** Fewer than three fail distance. Five or more cost at least 14 in reads alone. This proves the 13-unit minimum.

[Optimal.lean](Optimal.lean) proves the weight and incidence inequalities and the price bound for those necessary certificates. The derivation of the certificate hypotheses from distance and propagation above is written. [Witness.lean](Witness.lean) checks clean votes, linear error propagation, each target effect and the raw distance price. The Python tests also inject faults into every shot directly.

## W · A universal collision on seven wires

Now a single failing CNOT may flip any nonempty subset of its two output bits. Alternatively there can be one read flip. The gate sequence is still fixed.

Let its first gate be i→j and let k = i XOR j in one-based site labels. Use the allowed all-zero preparation. In world A place a single at i. In B place a pair at j and k. Both syndromes equal i. In A the first gate outputs ones at i and j. Flipping its control leaves only j. In B the first gate leaves j and k. At the first later gate touching k, a fault on its two outputs can exactly simulate the state without k. If no gate touches k, a single read flip does the same. If k is unread, even that flip is unnecessary. The final records coincide.

[Obstruction.lean](Obstruction.lean) proves this for every first-gate orientation and every finite suffix. Even granting the entire final word does not separate the two worlds. With no gates, the full raw panel still works. This obstruction is limited to this seven-wire menu. It makes no claim about extra ancillas, multiple shots, mid-circuit flags, or error-corrected gates.

## Independent failures · Where the advantage changes sign

Each read flips independently with p = 0.01. Each gate fails independently with probability q. Conditional on failure the three W patterns are equiprobable. Many faults are allowed in this calculation. No estimate here is a statement about real device error rates.

The best raw decision uses the original syndrome and all seven noisy readings. For each record sum the two prior-weighted likelihoods separately and charge the smaller mass. This gives the Bayes risk 0.00200407496752. Any selection of raw bits can be simulated from the entire readout, so it cannot beat that risk.

| Gate failure rate | Three-vote error | Lower error |
|---:|---:|---|
| 0% | 0.029800% | Three votes |
| 0.01% | 0.040378% | Three votes |
| 0.1% | 0.135753% | Three votes |
| 1% | 1.105792% | Raw |

Enumerate the 4⁶ gate patterns on the error vector. Let a_k be the error probability conditional on k failed gates after averaging over read noise. The error curve is the binomial mixture of a_k. For raw risk R, exact fractions give a₀ < R and a_k > R for each k ≥ 1. Divide the difference by (1−q)⁶ and substitute t = q/(1−q). The constant term is negative and every other coefficient is positive. The polynomial increases strictly on t ≥ 0. There is one crossover, bracketed by exact evaluation at q = 0.0016084706 and 0.0016084707. At q = 1 the raw method also wins.

The [tests](../../tests/test_hephaestus003.py) independently evolve the probability mass on the original seven-bit words and compare all four rates exactly. This is a crossover for the constructed majority decoder. No global stochastic optimality is claimed. The next experimental question is whether a measured distribution of correlated control and target faults falls on its winning side.

## Replay

From the project root with Lean 4.19.0, Python 3.12 and the repository test requirements installed, run `bash research/hephaestus003/check.sh`. It builds 002 in a temporary directory, checks both reports, prints the 18 Lean axiom audits and runs the focused tests. All experiments are finite and local. The probability calculation uses exact Python fractions. The physical interpretation, uniqueness argument for the risk crossing and the reduction to the lower-bound hypotheses are written arguments. This is a same-author report awaiting independent reproduction.
