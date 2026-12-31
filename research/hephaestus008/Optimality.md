# Why 3,270 units cannot suffice

This is the written reduction for the deterministic experiment in [the research note](README.md). [Price.lean](Price.lean) checks the arithmetic certificates. [Witness.lean](Witness.lean) proves the transcript criterion. [lower.py](lower.py) exhausts the final necessary conditions. The entire argument is not formalized end to end.

## One path that every policy must pay for

Supply initial word 000 and let all programs replay. A valid policy must abstain on the all-zero path. Drop any unobserved trailing calls. Suppose the policy costs at most 3,270, even on branches leaving that path.

For each program j, consider the alternative where only j renews, with triple mass zero. Every renewal draws 000 with probability .97 or one of 011, 101, 110 with probability .01 each. Until the next j, even a read after another program can reveal that same draw. Count the distinct coordinates read during this interval. Zero coordinates give no information, one matches zero with probability .98 and two or more match with probability .97. With s single-coordinate draws and p draws observed on at least two coordinates, the probability of the all-zero path is .98ˢ .97ᵖ. It must be at most .05.

Consequently each program requires at least 99 calls and 6s + 8p ≥ 790. Lean checks the latter by testing the largest p under 790 for each possible s. In particular, a program with exactly 99 calls needs at least 197 bit reads since 6s + 8p = 4(s+p) + 2(s+2p).

**A tempting wrong bound.** Charging the reads separately to all five programs gives 4,841. The intervals in different sole-renewal worlds can share the same purchased bit. That number applies to separate blocks only. During development this double count motivated the search for pooled policies.

Let K be the total number of bit reads, u the excess calls over 495, and e the smallest excess for any one program. The five setup prices sum to 29. Every bit costs at least two. The three inequalities are

```
2871 + 4u + 2K ≤ 3270
4(99+e) + 2K ≥ 790
5e ≤ u.
```

By `Price.global`, either all programs run 99 times with 197–199 reads, or one runs 100 times with exactly 197 reads total. Ignore the extra program's own success requirement in the second case. We have five or four programs left to consider.

## The final rare words

For each remaining j, condition on zero observations up to its final call. Its first 98 draws give that history probability at least .97⁹⁸. The last draw must permit success on **at least two** of the three rare words. Otherwise the failure probability is at least .97⁹⁸ × .99 > .05. Here permitting success only means that some continuation can correctly credit j. Granting probability one to each such word favors the policy.

If at most 195 bits preceded that call, **all three** rare words must permit success. The prefix has probability at least .97⁹⁷ × .98, and multiplying by .98 still exceeds .05. At most 194 preceding bits is impossible even with perfect success on all rare words. In this case the prefix probability is at least .97⁹⁶ × .98², and the last draw can still be 000. These minima follow by giving each draw its first read before any second read, since .98² < .97. No third read helps this path.

Thus each final call occurs in a gap ending at read 196 or later. Grant up to 199 slots, padding with repetitions of the last bit at the end if necessary. Padding cannot supply an actual success. All resource bounds below refer to real departures from the zero path.

## When can an intervention be credited?

There must be a changed coordinate whose two measurements have **only that program** between them, possibly repeated. Include the supplied initial word among the measurements. Otherwise make that program stale and all others fresh, with an interior triple rate. All eight words have positive probability. In each stretch between other programs the readings are consistent with one constant word, so the entire finite transcript is possible without the claimed intervention working. A deterministic policy would give false credit. The converse follows from exact retention. This is `Witness.credit`.

Consider several sole-renewal worlds which share the same history and current word. Suppose each needs a further execution of its own program before it can earn credit, even if every currently hidden bit is revealed. The following limits hold for the number of these worlds in which any success remains possible.

| Remaining spend | Maximum number |
|---:|---:|
| 5 | 0 |
| 12 | 1 |
| 19 | 2 |

Follow the continuation on which the current word stays fixed. Each candidate must be executed and followed by a read along this path. Until its execution all observations in that world equal the fixed word. At 12, two distinct calls cost at least 9, leaving only one bit. This shared read cannot credit either program and cannot fund another call.

At 19, three distinct calls cost at least 15, leaving at most two bits and no repeat call on the fixed path. If the first read follows at most one of the three, the last two are grouped with only one read and no money for a retest. If all three precede the first read, neither branch can pay for another call. If exactly two precede it, neither can get credit without a new call. On the unchanged branch the third candidate still requires a call and read, leaving no such retest. On the single opposite binary branch at most 19 − 9 − 2 = 8 remains, enough to retest at most one of the two. Thus three successes are impossible. The argument also covers earlier reads made before any candidate is tried, which only consume budget. The bound for five units follows from the six-unit cheapest observed attempt.

## Finite tail check

[lower.py](lower.py) gives the policy every possible success at read 196. At a first deviation at read k ≥ 197, consider the programs whose final calls on the zero path lie after k. Each such program can have only one remaining call. Two final draws with at most two read slots between them and the end would give all-zero probability at least .97⁹⁷ × .98² > .05. So if m final calls remain, the remaining budget is at most 5 + 7m. For m greater than two we impose no capacity restriction. With the extra call case, read 197 is the last and no retest is affordable.

The enumeration uses the following relaxations.

1. Sort the final gap indices, ignoring program names. Enumerate every coordinate sequence for the last four slots, or the last two with one extra call. Coordinate symmetry fixes the first coordinate. The prices have already been relaxed to two for every coordinate.
2. For each final program and each rare word w, find the first different read k following its last call. No difference means no success on w. If a set bit of w was last read before the final call and no other final call intervened between that reading and k, grant free credit. Treat every coordinate as known at slot 195, and ignore all intervening nonfinal calls. This even allows an unread set bit to be revealed free at divergence. Otherwise no set bit can give an isolated comparison without executing the candidate again.
3. Choose any two permissible words per program, or all three for a final call before slot 196. Group the obligations still requiring retests by the pair (k,w). Within a group, history and latch agree. Apply the capacity bounds separately to each group, even giving separate resources to different hidden words.

There are 56 × 27 gap and coordinate configurations in the ordinary case and 5 × 3 in the extra-call case. Neither relaxation admits a solution. The test suite also grants a fifth slot and checks that the actual winning suffix survives. This excludes every cheaper deterministic policy in the menu. The [3,271-unit construction](pooled.py) attains the bound.
