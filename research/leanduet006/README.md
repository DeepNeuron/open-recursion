# LeanDuet VI — The Geometry of Ontological Freedom

**Can two observers agree on every experiment while disagreeing on whether a physical update loses information?** Yes, for the specified interface. Orbit and Echo have eight reachable states each. Press A in Orbit and all eight remain distinct. Press A in Echo and they collapse to four. Yet every A/B lamp trace agrees, even when an observer chooses actions in response to previous readings. A calibrated reversible coupling of the hidden cells can expose the difference.

This is a standalone synthetic study. Two algorithms with different objectives construct possible implementations of a supplied law. The investigator supplied the representation, searched for a useful example and authored both algorithms. These are formal models of competing explanations. We did not measure two independent minds or identify the physical mechanism of a real instrument.

## Replay

From this directory run `bash check.sh`. The offline replay needs Lean 4.19.0 with Std, Python 3.12, a C11 compiler, Bash, sha256sum and cmp. No Mathlib or Python packages are needed. The script rebuilds in a temporary directory, compares all 38 printed axiom reports, reconstructs both machines, reruns the full census and checks an independent finite implementation.

## From the observable law to two mechanisms

We use the two-bit law from the preceding lamp experiment, included in law.json. L is the current lamp and H is the reading after one more A. The start is (1,0). All updates are simultaneous. XOR is written ⊕.

| Key | New L | New H |
|---|---|---|
| A | H | ¬(L ⊕ H) |
| B | ¬L | ¬H |
| Reset | 1 | 0 |

Represent H as R ⊕ S. The three cells start at (L,R,S) = (1,0,0). Both systems implement B as (¬L,R,¬S). We ask for two implementations of A.

| Model | New L | New R | New S | Distinct outputs of A |
|---|---|---|---|---:|
| Orbit | R ⊕ S | S | ¬(L ⊕ R) | 8 |
| Echo | R ⊕ S | R ⊕ S | ¬L | 4 |

In synth.py the Orbit search examines all permutations of the eight input states. The Echo search chooses one representative for each new observable state, discarding any additional distinction. Each search filters for the given law, full reachability and affine update rules. Six and two candidates, respectively, survive. Rank by total XOR and NOT gates on the two hidden outputs without sharing, then by the first output's cost and lexicographic truth tables. The objectives intentionally differ. The observations alone do not choose between them.

## The distinction that survives renaming

A and B are invertible in Orbit. In Echo, A sends both 100 and 111 to 000. Both states occur from reset, after the empty history and BA respectively. All eight states are reachable in each system. No permutation can turn an injective A into a noninjective A. This is information loss about the model state, without a thermodynamic claim.

The shorter way to see the obstruction is to compare histories A and BAA. The lamp ends dark for both. Orbit ends at 000 and 011. Echo ends at 000 twice. A sensor that could compare entire internal states for equality would distinguish them without naming any cell.

For arbitrary deterministic reachable systems with the same actions, Foundations.lean proves that a state renaming preserving the start, actions and output exists exactly when the systems agree on every output and on which pairs of histories reach the same state. If each pair of distinct states can be distinguished by some future experiment, output agreement alone implies a unique renaming. This is the usual minimal deterministic machine phenomenon.

In our example, equality of all future lamp readings within either model is exactly equality of (L,R ⊕ S). Each observable state therefore has two indistinguishable representatives. The minimal four-state account is unique up to renaming. The eight-state implementation is underdetermined.

## Which new experiments matter?

Add a deterministic button C. Let its two implementations be c and d. Write π(L,R,S) = (L,R ⊕ S). For this pair the following are equivalent.

1. Every experiment still gives identical lamp readings.
2. For all x and y with π(x) = π(y), we have π(c(x)) = π(d(y)).
3. A single operation f on the four observable states implements both new buttons after projection. In symbols, π ∘ c = f ∘ π and π ∘ d = f ∘ π.
4. All lamp readings agree through length six, including words using C repeatedly.

Condition 2 is sufficient by induction. A and B already preserve the relation and Reset restores it. The same argument covers any finite adaptive policy with shared initial memory, including fixed random choices. Old buttons, local hidden bit flips and swapping the hidden cells preserve the relation. An observer limited to those operations cannot expose the difference.

The converse is special to these systems. The following preparations reach the same precise state in the two models, or two opposite representatives inside one observable class.

| Observable pair | Two matching preparations | One crossed preparation |
|---|---|---|
| 00 | A, ABAB | BAA |
| 01 | B, BAB | BAAA |
| 10 | empty, BA | BABA |
| 11 | AB, ABA | ABAA |

For each prefix, press C and read L, then press A and read H of the post-C state. The readings compare the whole observable pair. In each row there are four possible post-C projected values, one per representative per machine. The three comparisons connect the four values. Equality along these links forces all four values to agree. The longest preparation takes four steps, hence six presses suffice. For common c = d the matching comparisons are automatic.

The twelve preparations are minimal for a fixed panel of this form when c and d may differ. Fewer than three comparisons in one row leave the graph disconnected, so distinct values can be assigned to its components. The four rows can vary independently. audit.py enumerates the comparison graphs and labelings. This lower bound is for one use of C per preparation with both post-control readings, not for every possible cost model.

### Shortest separating sequences

| Added operation applied identically | Shortest witness | Orbit | Echo |
|---|---|---|---|
| Flip R, flip S or swap R and S | None | Same | Same |
| R ← R ⊕ S | BAACA | On | Off |
| S ← S ⊕ (L AND R) | ABAACA | On | Off |

Both separating controls are their own inverses and leave the lamp unchanged immediately. The second certifies that six is a sharp bound. In the first experiment BAA prepares 011 versus 000. The coupling changes them to 001 versus 000. Only the final A makes the difference visible. Probes.lean checks the shorter words by a recursive decision tree, including resets.

**Calibration matters.** The old interface cannot establish what a hidden wire is named. In a control, relabel Echo within each observable class while fixing reset. All eight such labelings preserve the old theory. Reapplying the same coordinate formula without translating the instrument makes Echo end BAACA on in four labelings and off in four. Translating the instrument along with the states preserves every prediction. The experiment tests the combined model and calibration assumptions.

## Exhaustive audit

The pair and the analytic prediction were known before the registered census. The registration covers the census only. The C program computes the shortest distinguishing distance by breadth-first search of actual paired states. It separately checks the algebraic criterion and the twelve preparations. A shared reset cannot improve a shortest witness.

| Control family | No distinction | 2 presses | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|
| All 8⁸ common maps | 65,536 | 0 | 4,194,304 | 9,762,816 | 2,622,080 | 132,480 |
| Common permutations, a subset | 384 | 0 | 11,520 | 23,784 | 4,496 | 136 |
| Ordered pairs of hidden-only maps | 1,024 | 32,768 | 22,528 | 8,016 | 1,152 | 48 |

Each hidden-only map is one of 256 functions on (R,S), independent of L, leaving L unchanged. This family allows a different operation on each machine. The three procedures had zero disagreements. In a common map, each of four input classes can select one of four output classes, then each of its two states selects either output representative. This gives (4 × 2²)⁴ = 65,536. Permutations give 4! × 2⁴ = 384. For hidden-only pairs there are four induced maps on the parity bit and 2⁸ representative choices.

audit.py recomputes the permutation and paired hidden-only histograms in Python. It also checks the old quotient by partition refinement, every possible state renaming, joint local controls, calibration changes and the panel bound. These are same-author checks. The combinatorial counts are distinct from the Lean proofs. No uniform prior over instruments, claim of historical novelty, empirical generalization or independent replication is intended.

## Proof map

- Foundations.lean covers adaptive traces, the state-equality criterion and uniqueness of minimal reachable realizations.
- Worlds.lean proves projection, reachability, the collision and the failure of renaming.
- Freedom.lean proves the extension criterion, the finite panel and six-step completeness.
- Probes.lean proves compositional blindness, reversible couplings and shortest witnesses.
- Check.lean prints the axiom dependencies. The proofs use at most propext, Classical.choice and Quot.sound.

The six-step limit depends on the specified eight-state spaces, deterministic time-independent transitions, known reset and lamp. Extra memory in an instrument, noise, hidden side channels or larger realizations require separate analysis.

## After the census · a test that tolerates uncertain wiring

This is a subsequent mathematical corollary, outside the registered census. Run `bash calibration.sh` to check the seven additional theorems.

Suppose we know that C is the reversible coupling R ← R ⊕ S in the instrument's coordinates. We know the reset state and how to decode L and H. We do not know the wiring within a class of identical (L,H). A permitted coordinate change p preserves the view, fixes 100 and is injective. This gives eight possible choices per system, independently. In the original coordinates, pressing C implements the map c with p(c(x)) = couple(p(x)). This uncertainty is narrower than allowing an arbitrary new button.

The five-press BAACA is fragile. Exchange 000 and 011 in one machine's wiring and the forecast for that machine reverses. But fixing 100 also fixes its only partner 111. **Prepare BABA**. Orbit now sits at 100 and Echo at 111. Both lamps are on. The coupling preserves the former and turns the latter into a state of odd hidden parity. A reads that parity. Hence **BABACA gives off in Orbit and on in Echo**, for every permitted pair of wirings.

No adaptive policy can guarantee a correct distinction in five presses, even with the lamp visible after each press and reset available as a counted action. Calibration.lean keeps the calibrated Echo transcript fixed. For each branch it retains a bit for each of two possible Orbit wirings that have agreed throughout the branch. It proves that every five-step path retains at least one fixed rival and lifts the certificate to arbitrary policy memory. A policy that stops early can be padded. This is a worst-case guarantee for a single trial with a fixed wiring. It makes no promise about unmodeled errors, a moving calibration or alternative cost functions.
