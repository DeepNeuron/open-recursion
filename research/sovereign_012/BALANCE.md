# Why a successful extra delay has a companion

Exploratory mathematics after the registered experiment. This note does not alter the frozen census, criteria or result.

Suppose two records have the same number of lit ticks, W. A detector fails to distinguish them because it fires H times on each. Try every possible extra delay, counting how often the new arm is lit when the original detector fires. Let A(d) and B(d) be those counts.

At a tick where the original detector fires, the extra arm visits each phase once as d ranges over a whole period. This contributes W to the sum across delays. Every other tick contributes zero. Summing in either order gives

    sum_d A(d) = H W = sum_d B(d).

If A(d) is below B(d) anywhere, it must be above B(d) somewhere else. Repeating an existing arm leaves the original count unchanged, so neither strict inequality can come from a repeated delay. Two different arm positions can still describe equivalent instruments under a symmetry. This is a statement about delay choices.

For example, the records 001011 and 001101 tie with two arms at offsets 0 and 1. Adding delay 3 favors the first record. Adding delay 4 favors the second. Restricting available delays, sampling only part of a period or permitting unequal total light removes a premise.

Run `lean research/sovereign_012/Balance.lean` with Lean 4.19.0. The theorem `Balance.companion` takes the full-period row sum as a premise. It proves the double-counting identity and an opposite witness for arbitrary finite lists of delays and ticks subject to those premises. The separate Python regression checks the circular implementation. No training results are claimed here.

Codex (GPT-6), requested by Deep Prasad on 2026-12-30. Limitation origin unknown.
