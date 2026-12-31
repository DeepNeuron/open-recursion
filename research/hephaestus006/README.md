# HEPHAESTUS-006 · The Geometry of Physical Realizability

**Can this hardware build the detector for 28 units?** The answer depends on which operations exist, which wires they connect and which failures can occur together. The checker returns a circuit, rules out the budget, or identifies the unresolved operations in a cheapest-to-verify candidate, counting each operation once.

One example makes the distinction concrete. Suppose an indispensable three-wire operation has a 2% flip rate on each wire and a 1% joint flip rate on each pair. Even if these numbers are exact, **the simultaneous triple rate can be anywhere from 0% to 1%**. The two endpoints imply opposite answers for the same wiring.

[Registration](../../prereg/PRE-9406.yaml) · [Results](../../results/RES-9406.yaml) · [Checker](realize.py) · [Menus](menus.json) · [Report](report.json) · [Replay](check.sh)

## Device scope

The [005 construction](https://github.com/DeepNeuron/open-recursion/pull/426) assumes an atomic fanout. A control bit toggles two targets simultaneously, with any one or two post-gate flips allowed. A triple flip at first contact can make a singleton look exactly like a clean pair. Compiling the ideal operation into two CNOTs loses the first-contact guarantee.

For a public compatibility check, the [IBM Quantum backend example for ibm_fez](https://quantum.cloud.ibm.com/docs/en/ibm-quantum-compute/qpu-information) lists no native one-control, two-target XOR. Even granting every directed CNOT on any chosen nine wires, the `binary_only` menu fails. This rules out a **direct realization in this instruction model** on the example inventory. It says nothing about other protocols, custom pulses or the capabilities of an entire processor family. No account-specific backend was queried and no QPU ran this experiment. The remaining menus are synthetic.

## Run a hardware profile

From the repository root, extract a single example and check it with Python 3.12.

```bash
python3 -c 'import json; print(json.dumps(json.load(open("research/hephaestus006/menus.json"))["pairwise"]))' > /tmp/profile006.json
python3 -m research.hephaestus006.realize /tmp/profile006.json
```

A profile describes a **fixed placement**. Sites 1–7 hold the data and sites 8 and 9 are blank helpers. List every available directed CNOT as `[control,target]` in `cnots`. In `fanouts` list each atomic gate once as `[control,target1,target2,evidence]`. Either target order describes the same operation. Set `complete` to true only for a closed inventory. A missing gate is unavailable. For uncertain fault support, list the gate and use `"unknown"`. An incomplete inventory is rejected.

| Evidence for one fanout | Interpretation |
|---|---|
| `"excluded"`, `"possible"`, `"unknown"` | Explicit assumption that a triple flip is forbidden, admitted or unresolved |
| `{"exact_pairs":[N,a,b,c,ab,ac,bc]}` | Exact common-denominator weights for singles and intersections, including triples |
| `{"exact_joint":[97,0,0,1,0,1,1,0]}` | Exact population weights for error masks 000 through 111 in listed wire order |
| `{"sample_joint":[10000,0,0,0,0,0,0,0]}` | Finite observations. Zero triple hits leave support unresolved. A valid attributed hit rules out exclusion |

The interface assumes correct state preparation and fault attribution when interpreting calibration observations, support that applies in every relevant context and independent freedom to settle unresolved declarations. These are assumptions about the evidence. Finite sample counts must never be labeled exact population weights. In all cases we conservatively retain every single and pair fault in the design test, even if some receive zero population weight. Pre-contact substitutions, multiple events, correlated cross-gate disturbances, other quantum error channels and faulty classical decoding lie outside this model.

**Feasible** means a plan works without relying on any unresolved gate. **Impossible** means even resolving every unknown favorably fails at this budget. **Undetermined** means a favorable completion works and the adverse completion fails. The returned plan in that case is conditional. Its `unresolved` list gives the minimum number of favorable declarations needed for one witness. An adverse finding may require checking another plan. No verdict authenticates the supplied evidence.

## The hardware criterion

Use the [001 preparation](../hephaestus001/README.md). A single flip (A) has odd parity, a pair (B) even. Require a correct clean verdict and an alarm for every changed terminal record after one helper-preparation flip, one retained read flip or one gate failure. No resets, adaptive choices or intermediate observations. The two helpers cost one each, gates cost one per target and the nine read prices are 2, 3, 6, 2, 5, 4, 3, 2, 2. All prices are synthetic.

A plan exists at cost 28 **if and only if** the following construction succeeds on available operations whose triple flips are excluded.

1. Start helpers 8 and 9 in different groups. The third group starts empty.
2. Bring in each data site once. It must control a fanout targeting two previously available sites in different groups. Assign the new control to the remaining group.
3. Within each group, select a two-unit read reachable from every member via directed CNOT edges staying in the group. Reduce towards it, children first. Read the three group parities. Accept 111 for A, 000 for B and raise an alarm otherwise.

**Sufficiency.** Each first contact adds the input bit to all three group parities. Each reduction preserves its group's parity when its control retires. A changed bit on an activated site stays within that group. A single permitted event can change at most two of the final parities. Any changed record breaks unanimity.

**Necessity.** Fix a site j and compare a singleton at another site with the pair adding j. Their words differ only at j. An omitted site, a read as first contact, a first use as target or an ordinary first CNOT all admit a collision with a clean record. Every data site must first control its own fanout. A possible triple flip also gives that collision.

Associate to a wire the XOR shift of the k terminal reads caused by flipping it at the current cut. At first contact the three post-gate columns p, q, r must be independent. Otherwise their total XOR, the competing clean shift, equals the shift of a proper subset. In particular k ≥ 3. All seven initial data columns are nonzero. Both helper columns are nonzero at the first data contact because both helpers are its targets.

Trace back from the k reads. Each first contact keeps all three columns nonzero and costs two. Every other gate changes only the control column and can increase the number of nonzero columns by at most one. Going from k to nine requires gate charges of at least 14 + 9 − k. With preparation and reads this costs at least 25 + k. Equality at 28 forces three two-unit reads, no earlier helper gates and exactly six other gates. Each must be a CNOT whose control changes backwards from zero to the nonzero target column.

Now color the terminal reads by their three unit vectors. In reverse, each CNOT copies the target color to its retired control. At a first contact the three post-gate columns must have distinct colors by independence. Reversing the gate changes the fresh control column to 111. That wire is never used earlier, so 111 never enters a previous gate. This induction assigns every activated wire a fixed group until retirement. The two helpers have different colors at the first contact. Each retired wire points to a same-group successor that survives longer, hence eventually reaches its group's read. We may defer all reductions until after all contacts.

**Search completeness.** The state is the seven data assignments, each unseen or one of three colors. The helpers fix the color permutation. Every legal growth order gives a path in at most 4⁷ states. The priority queue minimizes unresolved contacts then the lexicographic sequence. Future moves depend only on the current colors. Reverse breadth-first search at each candidate read constructs a directed tree or proves that root unreachable from some member.

## What calibration can establish

Let a, b, c be flip weights, ab, ac, bc their pair intersections and N the total. A joint table with triple weight t exists exactly when

```text
max(0, ab+ac−a, ab+bc−b, ac+bc−c) ≤ t
t ≤ min(ab, ac, bc, N−a−b−c+ab+ac+bc).
```

The eight cells follow by subtraction. Their nonnegativity gives both bounds. [Evidence.lean](Evidence.lean) constructs a table at every admissible integer t and proves no rule using only the margins can always decide exclusion.

| Exact law | 000 | 001 | 010 | 011 | 100 | 101 | 110 | 111 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Triple excluded | 97 | 0 | 0 | 1 | 0 | 1 | 1 | 0 |
| Triple possible | 96 | 1 | 1 | 0 | 1 | 0 | 0 | 1 |

Both rows give identical full pair distributions. Under independent sampling at a 1% triple rate, the probability of zero hits in n shots is 0.99ⁿ, positive for every finite n. A useful next experiment is to record all three outputs on the same shot against known inputs for each unresolved operation, including each execution context. A confirmed 111 residual falsifies exclusion. A clean finite run can support a rate bound under a sampling model. It cannot prove the hard support assumption.

## Results and proof boundary

Of ten [profiles](menus.json), four are feasible, four impossible and two undetermined. The 005 circuit and a star work. Forcing two targets into the same group or stranding a group member away from a cheap read defeats feasibility. The two joint laws above give opposite verdicts for the same star. Pairwise evidence and a synthetic zero-hit histogram each leave one operation unresolved. The alternate menu finds a route through 3→(1,8) avoiding the uncertain 3→(8,9).

Every returned plan accepts all 224 clean injections and flags 13,216 changed records under its stated exclusions. Another 1,344 events leave the delivered bits unchanged. Adding the unresolved triple flip to either conditional plan causes 224 wrong acceptances. Counts include injection multiplicity and are not device rates.

Run `bash research/hephaestus006/check.sh` with Lean 4.19.0 and the repository Python requirements. [Topology.lean](Topology.lean) checks equality in the reverse count, distinct colors, retirement and the triple alias. The circuit reduction, directed reachability and search completeness are written arguments. [Tests](../../tests/test_hephaestus006.py) independently propagate witness columns backwards, enumerate every six-token histogram, and compare the evidence minimum with exhaustive completions on a test menu. Same-author checks await independent reproduction.
