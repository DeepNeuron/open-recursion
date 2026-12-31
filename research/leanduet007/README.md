# LeanDuet VII — The Geometry of Ontological Translation

Orbit and Echo can each keep their eight-state model. With just a local state, each understands exactly **16 of the other's 256 Boolean claims** across all histories. For full translation in either specified direction, one extra bit of action history suffices. A single public tracker that works **both ways** needs four states. Its current value together with the public view determines both private states.

The [VI experiment](../leanduet006/README.md) supplies the machines. We consider synchronized actions A and B since reset. Each party knows its own full state. A decoder can use that state and the current tracker value. It has no additional history or clock. A tracker is a deterministic finite memory updated after each action, starting from a known value. Reset resets everything. The problem is lossless reproduction of the other model's state for that history. The result neither identifies which model is real nor demonstrates two autonomous agents learning a language.

## The shortest dispute

| Shared history | Orbit | Echo | Orbit's private bit |
|---|---|---|---|
| A | 000 | 000 | 1 |
| BAA | 011 | 000 | 0 |
| ABAAB | 000 | 011 | 1 |

For the first two histories, any single answer from Echo state 000 about Orbit's bit is wrong on one history. The first and third give the reverse obstruction. Every state is reachable. No state-only translator works in either direction.

## Recover the dictionary

The first two public tests are the lamp now and the lamp after A. In VI coordinates (L,R,S), write their pair as V = (L,R XOR S). Use the following private coordinates.

- Orbit uses p = NOT (L XOR S).
- Echo uses q = NOT (L XOR R).

Each of (V,p) and (V,q) is a reversible change of coordinates within its own machine. The same symbol need not name the same physical wire. Start from V = (1,0) with p = q = 0.

| Action | Next V from (L,H) | Next p | Next q |
|---|---|---|---|
| A | (H, NOT (L XOR H)) | NOT p | 1 |
| B | (NOT L, NOT H) | p | NOT q |
| Reset | (1,0) | 0 | 0 |

All 16 combinations of (V,p,q) occur. Translation.lean provides a word of length at most five for each. Within any V, each Orbit state occurs with each Echo state. Consequently, for **any** answer type, f(Orbit) = g(Echo) after every history exactly when both use the same function of V. An exact Boolean claim chooses four answers, giving 16 possibilities. This dictionary is closed under Boolean operations and precomposing with the shared actions. It is maximal for state-only claims.

The audit derives the reachable relation from the opaque VI transition tables and reset. It independently builds the predicted dictionary from lamp signatures. No private coordinate or preassigned pairing is used for that comparison. We supply the common action names and observation interface.

## Why a public two-way tracker costs two bits

For translation to Orbit, count A modulo two. For translation to Echo, set a bit on A and toggle it on B. These compute p and q. Each direction needs at least two tracker states by the table above. Maintaining both gives a four-state translator.

For necessity, fix any public view V and consider two histories with the same tracker value. After A their public views still agree, even if the update sees the views on both sides of the action. Echo now has q = 1 in both histories. Exact Echo-to-Orbit decoding forces the new Orbit bits to agree. A flips p, so the old p bits agreed. The original Orbit states therefore agreed too. Exact decoding in the opposite direction forces the old q bits to agree. Hence each of four private pairs requires a different tracker value at every V.

**Disclosure follows even with an oversized tracker.** A third observer with the protocol, current public view and current tag can recover both private coordinates. Anyone retaining the entire action history can also simulate both systems directly. These are statements about access to model distinctions, without a secrecy claim.

A different interface lets the tracker see the old Orbit state during updates. Maintain just d = p XOR q. On A replace d by the old p. On B toggle d. Each party recovers the other bit using its own. One snapshot of (V,d) leaves two possible private pairs. But logging d immediately before and after A exposes the earlier p as the second reading and the earlier q as their XOR. Snapshot ambiguity does not persist in a transcript.

## BRIDGE and CYBERAN

This finite example implements the [proposed interchange roles](../../docs/ECOSYSTEM_ARCHITECTURE.md) at the level of a single Boolean claim. A glyph carries a source, identifier, truth table and provenance label. BRIDGE retains the original claim, the target state, candidate answers, witness histories, any omissions and the response. Review status is separate from truth status. A source can raise an objection that the receiving vocabulary cannot settle.

For a receiving record y, preserve every Boolean value obtained by some compatible source history. The Lean theorem least_lossless proves that **every** lossless set-valued relay must include these answers. Both values mean unresolved. Missing required representatives trigger incomplete coverage, even where the submitted subset looks unanimous. The code recomputes candidates from the frozen model. A contradicting response triggers review even after a claim has been translated exactly.

| Echo receives a claim about p at 000 | Status | Response “false” warrants review |
|---|---|---|
| Complete docket | Unresolved | Yes |
| Only the BAA representative retained | Incomplete | Yes |
| Context p = 1 supplied | True | Yes |
| Context p = 0 supplied | False | No |

The supplied bit is sufficient context only if correct. These findings concern model semantics. They cannot establish provenance, intent, institutional legitimacy or which history occurred. A witness word demonstrates compatibility. It is not an event log. This is an offline example with no filing, training, identity verification, policy changes or authority to act.

## Replay and evidence

Run `bash research/leanduet007/check.sh` from the repository root with Lean 4.19.0 (Std), Python 3.12, Bash and cmp. The proof file also runs alone with Lean. The Python replay reads the adjacent VI machines.json.

| Labeled tracker states | Tables | To Orbit | To Echo | Both |
|---:|---:|---:|---:|---:|
| 1 | 1 | 0 | 0 | 0 |
| 2 | 16 | 1 | 1 | 0 |
| 3 | 729 | 34 | 34 | 0 |
| 4 | 65,536 | 2,142 | 2,256 | 6 |

Each tracker starts at 0, with one transition table per action. Unreachable labels count in this census. The six successful four-state tables are exactly the six relabelings of (p,q) fixing reset. That uniqueness check is a post-census observation restricted to action-only updates. The Lean lower bound covers all public-view-assisted updates.

- [Registration](../../prereg/PRE-9467.yaml) and [result](../../results/RES-9467.yaml) distinguish exploratory work from the census. The disclosure, transcript and complaint analyses are supplementary.
- [Translation.lean](Translation.lean) checks the VI coordinate change, maximal dictionary, directional and two-way bounds, disclosure, assisted updates, two consecutive records and the set-valued relay. The file prints 29 axiom reports. Only standard Lean axioms occur.
- [audit.py](audit.py) enumerates all 65,536 Boolean predicate pairs and 66,282 tracker tables. It checks functionality by traversing the reachable product with each tracker. The proof and census use different representations but have the same author.
- [bridge.py](bridge.py) checks the six renamings, then both directions, all 256 masks, all eight receiver states and both directional bits. [cases.json](cases.json) gives replayable examples. The bridge is a minimal research interface, independent of any production schema.
- [Regression tests](../../tests/test_leanduet007.py) use the original VI tables, including four explicit histories that force four memory states. The computational histograms and Python adapter have not themselves been verified in Lean.

## Extension to disjoint languages

The supplementary Contact.glue theorem starts with arbitrary types X and Y. Connect a source and target state when their pairing is admissible in the declared scope. A dictionary is exact on every edge if and only if the combined answer is constant on each connected component, including paths that cross between languages many times. This describes precisely what can be shared without choosing canonical names. Agreement on a consequence can survive when the whole native report cannot be recovered.

If nothing excludes any pairing between two nonempty types, only constant answers survive. An empty contact record is different. It validates every edge condition vacuously and furnishes no witness. The relay requires an actual witness to settle a claim. It preserves the observation through interpretation failure. It does not infer shared reference from agreement alone.

For this concrete pair, Contact.separate checks a further intervention. Reprepare the **source** in each competing state, apply the calibrated VI coupling C and read the lamp after A. The outcomes differ in every two-state ambiguity class in both directions. An experiment on the receiver alone cannot restore a distinction it has already erased. The source, a prepared copy or trusted context must be available. This probe assumes known wiring, a broader interface than the old A/B language, and permission to use it.
