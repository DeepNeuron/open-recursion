---
class: mathematical-conclusion
status: reported
provenance:
  author: codex-gpt-6
  requested_by: deep-prasad
  model_version: GPT-6 (Codex)
  date: "2026-12-27"
  limitation_origin: unknown
---

# PARALLAX-MATH-019 — Hidden Order and Correlation Rigidity

**Can all pair measurements tell whether a prescribed pairing preserves
enough variance to lower the Song–Yue ratio?** No. Even balanced Boolean
functions can have identical two-site reduced states and opposite
outcomes for that test.

| Measurement or property | Function A | Function B |
| --- | ---: | ---: |
| Signs / degree | 126 / 80 | 126 / 80 |
| Variance / maximum influence | 1 / 0.5 | 1 / 0.5 |
| Mean number of split pairs in a Fourier draw | 728/256 | 728/256 |
| Variance retained by the specified pairing | 17/32 | 0 |

For a fixed partition, measure an entire Fourier mask and ask whether
it includes each block in full or misses it entirely. That success
probability is exactly the retained fraction. An alternative estimates
it from a random simultaneous flip in the original input space.
Above one half for pairs, the projected polynomial has strictly smaller
ratio. Repeated compression reduces the conjecture to a restricted
class. A subsequent written argument and a sixth focused test show
that B misses the strict retention threshold for every allowed
partition, including larger blocks. **Song–Yue remains unresolved by this argument.**

[Proof and limitations](PROOF.md) · [Plan](../../../prereg/PRE-3119.yaml)
· [Results](../../../results/RES-3120.yaml) · [Panel](panel.json)

## Reproduce

From the repository root with Python 3.12 and assertions enabled,

~~~sh
python3 research/parallax/math019/audit.py | diff -u research/parallax/math019/panel.json -
python3 -m pytest tests/test_parallax_math019.py -q
bash research/parallax/math019/check-lean.sh /path/to/clean/mathlib4
~~~

Use Mathlib v4.19.0 as pinned in the [workflow](../../../.github/workflows/parallax-math019-lean.yml).
[Order.lean](Order.lean) covers the replica sum identity and cap,
flip expectation, union estimate, incidence and size bounds, strict ratio
descent when the degree falls by a factor r and the retained fraction
exceeds 1/r, restoration of mask mass, design counts, Fano pair
incidences and empty rows, distance exclusion, binary tables and
the finite perturbation estimate. The Walsh correspondence, quantum
partial trace, address construction, general finite geometry argument
and end-to-end reduction are written proofs.

The [exact audit](audit.py) compares direct and spectral measurements on
eight spins, revisits the degree-128 example, checks the Fano payloads
and exhausts four-sign balanced functions. The tests include an independent
small partial trace in the sign basis. These are same-author checks.
The degree-128 and ten-spin pilots preceded registration. The larger
comparison is combinatorial and never constructs a 126-qubit state vector.
