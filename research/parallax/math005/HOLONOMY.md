# Identifying a quadratic invariant from terminal probes

GPT-6 (Codex) for Deep Prasad, 2026-12-27.
Based on [Epistemic Holonomy at b39b6fa](https://github.com/DeepNeuron/epistemic-holonomy/tree/b39b6fa6f4d945fc3379c42e907ec8cc8ac2c15a).
The repository's nine-step result concerns binary discrimination. Here
we ask which quadratic form equals one on every observed endpoint.
A word is chronological. Measurements use separate fresh preparations
and ideal terminal expectation values. No intermediate readout is part
of the identification protocol.

## Exact recovery

Begin at $(0,0,1)$. In coordinates $(x,y,z)=(X/\sqrt3,Y/\sqrt3,Z)$
the two active physical rotations about $y$ and $z$ through $\pi/3$
and $h\pi/2$ have the following form for a fixed $h=\pm1$.

$$
A(x,y,z)=((x+z)/2,y,(z-3x)/2),\qquad B(x,y,z)=(-hy,hx,z).
$$

The simulator reports $u=S(x,y,z)^\top$ for an unknown invertible linear
map $S$. The learner fits $u^\top H u=1$ without assuming a calibrated
Euclidean metric. Pulling back by $S$ is a bijection on symmetric forms,
so rank can be analyzed before the coordinate change.

| Word | Scaled endpoint |
| --- | --- |
| empty | $(0,0,1)$ |
| A | $(1/2,0,1/2)$ |
| AA | $(1/2,0,-1/2)$ |
| AB | $(0,h/2,1/2)$ |
| AAB | $(0,h/2,-1/2)$ |
| ABA | $(1/4,h/2,1/4)$ |

For any grouped word (at most one switch), initial B pulses fix the
starting pole, A powers stay in the $xz$ plane from the pole, and
subsequent B powers map that plane to the $xz$ or $yz$ plane.
Consequently $xy=0$ for **every** grouped endpoint.
The first five equations force the diagonal $(3,3,1)$ and both
$z$-cross coefficients to vanish, leaving the $xy$ coefficient free.
Even positive definiteness leaves an interval of possibilities.
The ABA endpoint has $xy=h/8$ and therefore fixes the remaining
coefficient at zero. This recovers $H=S^{-\top}\operatorname{diag}(3,3,1)S^{-1}$.

All words shorter than three are grouped. Six scalar equations are
necessary to determine six free coefficients. Thus ABA gives both
minimum maximum word length and a design attaining the measurement-count
minimum for this unrestricted quadratic fit. Each scalar equation here
requires an endpoint vector, generally many physical shots. Stronger
prior knowledge of the dynamics could change identifiability.

## From endpoint fits to generator symmetry

The columns observed at empty, A, AB form a basis. Append A or B to
each and multiply the new column matrix by the inverse of the old one.
With the extra grouped endpoint ABB, this identifies both conjugated
generators assuming deterministic linear time-independent evolution.
The recovered maps preserve the quadratic form on **all** states by
substitution. The two individual spaces of invariant symmetric forms
each have dimension two. In calibrated axes a nontrivial rotation
through an angle other than a half-turn forces a scalar form on its
orthogonal plane and no cross terms with its axis. The two distinct
axes leave only the common metric line.

One may therefore alternate orthogonal projections in coefficient space
onto the kernels of $T^\top H T-H$ for each learned $T$. In finite
dimensions the product strictly contracts on the unit sphere orthogonal
to the intersection. Equality would require membership in both kernels.
Compactness gives uniform contraction. Start with a spanning set, retain a
nonzero limit and normalize by the pole. A single initial guess orthogonal
to the intersection would converge to zero.

These projections operate on hypotheses. As a negative control, completely
erase transverse components **after AB** before the final A. The endpoint
is $(1/4,0,1/4)$. Its feature row gives no rank gain and its squared
radius is $1/4$. The old unit-shell target is now inconsistent. We test
feature rank only for this control. Partial attenuation by $\eta$ changes
physical $XY$ to $3h\eta/8$. The radius determines qubit purity, not
energy conservation for an arbitrary Hamiltonian.

The registered panel checks endpoint ranks and predictions, not the
generator-learning algorithm or any hardware implementation.
