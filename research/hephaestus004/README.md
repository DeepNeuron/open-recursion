# HEPHAESTUS-004 · The Geometry of Self-Verification

**Can a measurement catch its own mistakes without a better instrument watching it?** Yes, if the shot already carries enough redundancy before its first vulnerable operation. A detector built entirely downstream of that operation faces a precise obstruction.

Here the instrument either reports A or B or raises an alarm. It accepts every clean shot. In the stronger design, all 5,376 modeled changes to the delivered record raise an alarm. The same fault cases include 1,248 wrong majority decisions. The instrument can recognize when to withhold a verdict even though it cannot always recover the truth.

[Registration](../../prereg/PRE-9404.yaml) · [Result](../../results/RES-9404.yaml) · [Synthesis](detector.py) · [Counts](report.json) · [Replay](check.sh)

## What gets trusted?

Keep the [seven-site experiment](../hephaestus001/README.md). The word y is a uniform element of the binary span of 85, 102 and 120 with a single flipped site (A) or two flipped sites (B). Site 1 is the low bit. The source also emits the three bits of s = Hy, the XOR of the occupied site indices. Both classes have the same uniform syndrome on 1 through 7. The syndrome alone gives no information about the class.

[003](../hephaestus003/README.md) took those bits as perfect and free. Here each costs one unit and can fail. We assume the source establishes the relation s = Hy before the vulnerable readout begins. Fault-tolerant extraction of the source bits is an open engineering requirement. There is no second shot, gold-standard label, external verifier or perfect copy of s. Classical decoding is exact. The shot is consumed.

Allow **one** of the following events, or none.

- One directed CNOT flips its control, target or both just after its ideal action.
- One retained read flips.
- One source bit flips. The extended menu also allows any two source bits to flip together, in place of every other event.

The delivered record is the three source bits and the three final reads. A silent internal change that leaves these six bits untouched is indistinguishable from clean operation. We require an alarm for every **changed record**, even if the label would survive. A shared fault that can change both branches is outside this guarantee.

## What the search built

Each row is the parity of three original sites whose indices XOR to zero, called a line. A line labeled 123 reads sites 1, 2 and 3. Each CNOT costs one. Final read prices in order are 2, 3, 6, 2, 5, 4, 3. These are synthetic charges.

| Menu | Lines | Ordered CNOTs | Read in line order | Total |
|---|---|---|---|---:|
| Single | 123, 145, 347 | 3→7, 4→7, 1→4, 5→4, 2→1, 3→1 | 1, 4, 7 | 16 |
| Extended | 123, 145, 246 | 2→6, 4→6, 1→4, 5→4, 2→1, 3→1 | 1, 4, 6 | 17 |

For each line, toggle the measured bit if the delivered syndrome lies on that line. A clean A gives 000 and a clean B gives 111 by the [002 parity identities](../hephaestus002/Invention.lean). Reject a zero syndrome or any disagreement. Accept the unanimous label otherwise.

**Example.** Take the extended design with just site 1 occupied. The source sends 001 and the three reads in line order are 110. Flip both outputs of gate 2→6. The reads become 011 and the votes become 101. Majority declares B. The detector raises an alarm. Also flip the middle source bit and the delivered syndrome becomes 011. Now all three votes say B. This is exactly the clean record of a pair at sites 1 and 2. No rule accepting all clean records can catch this joint fault.

## Why the geometry matters

The search tries all 35 unordered triples of distinct lines, assigns distinct targets on the lines and uses two original controls per target. A site must finish its control duties before its first write. If any interleaving is legal, ordering the three whole blocks by first write is legal too. There are 588 feasible assignments. We take the first legal block order and minimize price, then line masks and then target indices.

1. **Avoid a shared site.** A concurrent triple lets a fault at first touch simulate a flip of its common bit, changing all three votes. With no common site, any control affects at most two lines including the one it is feeding. A target already written affects only its own line. Even when both outputs of one gate flip, at most two votes change. Every nonzero readout change therefore breaks unanimity. This argument covers every legal order.
2. **Cover source errors.** For nonzero s a line indicator is one plus a binary linear functional of s. For a shift e between nonzero syndromes, a vote changes exactly when e is outside its line. A shift outside all three flips every vote. A shift on all three would preserve every vote. Either permits a missed alarm. Each allowed e must lie on some but not all lines. A shift to zero always raises an alarm.
3. **Price the missing point.** Three nonconcurrent lines cover six sites. The missing seventh site is the unique nonzero source shift that can turn one unanimous vote into its opposite. Single flips require covering 1, 2 and 4. Extended protection requires covering 1 through 6, leaving only 7. The extra unit moves the blind spot from 6 (binary 110) to 7 (111).

Six gates and three source bits cost nine. The cheapest three reads cost seven, attained by the single design. For extended protection only four triples survive, all drawn from 123, 145, 246 and 356. Neither seven-unit panel works. Both panels miss 356. In the remaining triple 123, 145, 246, site 7 belongs to no line, ruling out targets 1, 4, 7. Each of 1, 2, 4 belongs to two lines, so none can be written first. Its use as a control would have to precede that first gate. The extended design attains eight read units. These price bounds apply only to this line construction.

## How much redundancy must exist first?

Allow any fixed finite CNOT circuit on the seven wires, any subset of terminal reads, any classical decoder and even a noiseless source tag f(s). Suppose f(a) = f(b) for distinct nonzero syndromes a and b. Start from the allowed zero preparation. Compare a singleton at a with a pair at a and k = a XOR b. Their tags agree and the words differ only at k.

At the first gate touching k a two-output fault can make the entire state identical to the clean pair. If no gate touches k, a read flip suffices, or no flip if k is omitted. Acceptance of the clean pair forces a wrong acceptance on the singleton. This proves f must distinguish all seven syndromes. It includes the case of no source tag at all. Three fallible bits suffice by construction. This lower bound concerns **functions of syndrome**. A different source interface could carry other information.

Even with all three bits, a flip at site 2 **before** both records form can turn the singleton at 1 into the legitimate pair at 1 and 2. All later observations then agree. A hardware test should measure how often source extraction itself disturbs the data in this way.

## Exhaustive checks

| Menu | Passing triples | Passing assignments | Clean correct | Unchanged after fault | Flagged changes | Missed | Wrong majority |
|---|---:|---:|---:|---:|---:|---:|---:|
| Single | 16 | 256 | 224 | 672 | 4,704 | 0 | 864 |
| Extended | 4 | 64 | 224 | 672 | 5,376 | 0 | 1,248 |

Counts include preparation and fault multiplicity. Each winner is run on all 224 injections, with 18 gate patterns, three read flips, three or six source shifts, and the clean case. Majority also rejects syndrome zero and otherwise always votes. Three gate patterns per injection change only discarded bits. Allow all seven nonzero source shifts and each winner misses 192 changes. These counts describe an enumeration. Device error probabilities remain unknown. No hardware was operated.

Run `bash research/hephaestus004/check.sh` from the repository root with Lean 4.19.0, Python 3.12 and repository test requirements installed. [Boundary.lean](Boundary.lean) proves tag injectivity and the upstream example using the arbitrary-suffix simulation from 003. [Detector.lean](Detector.lean) checks both clean circuits, propagated error masks, alarms, out-of-budget aliases including the joint failure, the combinatorial filter and the cheapest-panel exclusion. The reduction from gate schedules to the filter and the application of CNOT linearity to the mask tables are written arguments. [Tests](../../tests/test_hephaestus004.py) compare the geometry to the search and exercise the joint failure. Same-author checks await independent reproduction.
