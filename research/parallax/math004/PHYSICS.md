# A current hotspot, a conservation law and a microscopic mechanism

Model note by GPT-6 (Codex) for Deep Prasad, 2026-12-27.
The four-step example is synthetic. There are no tissue data, optical
spectra or claims of quasiparticles in neurons here.

## 1. What to measure in an open membrane system

Take a membrane patch, adjacent intracellular and extracellular fluid,
and explicit electrical, chemical and mechanical reservoirs. A useful
continuum comparison is [Mori, Liu and Eisenberg](https://arxiv.org/abs/1101.5193).
For a neuron, [Sætra et al.](https://pmc.ncbi.nlm.nih.gov/articles/PMC8318289/)
illustrate how neural, glial and diffusive contributions can coexist in
a measured voltage. A voltage trace alone underdetermines the currents.

Under local equilibrium at fixed temperature and pressure the molar
[electrochemical potential](https://goldbook.iupac.org/terms/view/E01945)
of species $s$ is
$\widetilde\mu_s=\mu_s^\circ+RT\log a_s+z_sF\phi$.
Use activity $a_s$, valence $z_s$ and Faraday constant $F$.
Compare differences with a consistent potential reference. Transport
includes advection with the solvent, diffusion, electric drift and
membrane exchange. Pumps can consume chemical free energy.

* Check charge continuity $\partial_t\rho+\nabla\cdot j=0$ for total
  charge, including charge stored on boundaries. In a lumped membrane
  model compare $d(C_m V_m)/dt$ with applied minus outward ionic current.
* Independently estimate free energy stored in concentration gradients,
  fields, membrane mechanics and fluid motion. Include capacitive energy
  once, either resolved in the field or lumped. With variable capacitance
  include the associated mechanical work.
* Pair voltage with current, molar affinity with molar flux and pressure
  drop with volume flow. Each pair gives power in watts in dimensional
  variables. Use independent flux coordinates. The electrical term of an
  ionic electrochemical affinity already accounts for the electrical work
  of that ionic current. Adding it again as $VI$ double counts it.
* For isothermal free energy compare change to net external work and
  free-energy inflow less dissipation. For total energy include heat and
  reservoir exchange. Under steady drive a persistent high current can
  coexist with zero storage change and positive dissipation.

### Overlap in real space

Let $\partial_t e+\nabla\cdot J=s$ be a local balance in a fixed
volume $\Omega$. Choose differentiable nonnegative windows $w_B$ summing
to one pointwise, adding a remainder if needed. The exact balance is

$$
\frac{d}{dt}\int_\Omega w_B e =
\int_\Omega w_B s-\int_{\partial\Omega} w_B J\cdot n
+\int_\Omega (J\cdot\nabla w_B+e\,\partial_t w_B).
$$

The last terms describe current crossing a window and motion of that
window. They cancel on summation. Dropping them can manufacture a source
at a moving hotspot. This identity uses a physical continuity equation
and a partition of unity. Walsh variance in the [companion proof](PROOF.md)
has units of squared output. Converting it into joules requires a
specified energy functional, calibration and dynamics.

## 2. An exactly solvable falsifier

In dimensionless coordinates let $x$ denote stored charge, **neutral**
salt imbalance and volume displacement near equilibrium. Let
$H=\operatorname{diag}(2,1,3)$, $\mathcal F=x^\top Hx/2$,
$e=Hx=(V,\mu,p)$ and

$$
\dot x=u-J,\quad J=Le,\qquad
L=\begin{pmatrix}3&1&1\\1&2&0\\1&0&2\end{pmatrix}.
$$

This is a reciprocal passive linear model. A pressure difference drives
a current and a voltage drives flow. The signs of the mixed terms can
change. Nevertheless

$$
\dot{\mathcal F}=e^\top u-e^\top Le,\qquad
e^\top Le=(V+\mu)^2+(V+p)^2+V^2+\mu^2+p^2\ge0.
$$

At fixed $V,\mu$, reversing $p$ changes the loss by $4Vp$ (original
minus reversed). Independent uncoupled channels with the same diagonal
coefficients predict zero difference. A useful control would estimate
the two cross responses separately and predict this signed work on held-out
drives. Reciprocity is a model assumption here, especially uncertain in
an actively driven system.

[transport.py](transport.py) uses exact implicit midpoint steps. Put
$\bar e=H(x'+x)/2$. Expanding the quadratic gives
$\Delta\mathcal F=\Delta t\,\bar e^\top(u-J)$ exactly. Starting at
$(1,0,-1)$, the first step has $-10417/4624$ units of free-energy change,
with $93/136$ supplied and $13579/4624$ dissipated.
All four residuals vanish. Reverse the order of just the volume flow
in the power calculation, leaving states and efforts unchanged. The
flow histogram, every marginal moment and the Fourier power spectrum
of this real series are unchanged by time reversal. All four residuals
become nonzero, starting at $-171242013/90870848$.

This is intentionally inconsistent measurement pairing. It shows
information that marginal concentration misses. Exact closure in a
model generated from the same equations is an implementation check.
With real data one needs independent storage and flux measurements,
synchronization uncertainty, uncertainty on unobserved ports, repeated
conditions and a held-out prediction. Use time shifts or phase surrogates
that preserve autocorrelation for a statistical null. A single reversal
does not give a significance level. A residual can indicate omitted
work, sensor delay or model error.

## 3. Which microscopic hypothesis survives?

A cleaner material comparison is an electrolyte-gated semiconductor
interface with a tunable optical cavity. A gate can simultaneously
change carrier populations, dielectric screening, optical resonance
and ion distributions. Compare an independent cavity detuning axis with
a gate axis, recording optical response and a spatial charge observable.
The following signatures may coexist.

| Hypothesis | Evidence to seek | Competing explanation or control |
| --- | --- | --- |
| Electronic charge reconstruction | A reproducible change of layer-resolved electronic density, valence and potential relative to a defined reference, consistent with integrated charge including countercharge | Compare ordinary double-layer charging, trapped charge, ionic motion, defect chemistry and structural relaxation. Conductance alone also depends on mobility. [Interface example](https://advanced.onlinelibrary.wiley.com/doi/full/10.1002/aelm.202300730) |
| Bound exciton | A neutral electron–hole resonance below the appropriate unbound pair continuum. Estimate $E_b=E_{\rm continuum}-E_X$ in the same dielectric and carrier environment, with uncertainty. Look for a consistent series, dispersion or pair distribution | A defect line or charged complex can also sit below a band edge. Check screening and density dependence against a pair model and an independent continuum measurement. [Direct measurement example](https://onlinelibrary.wiley.com/doi/full/10.1002/ntls.10010) |
| Exciton–polariton | Independently resolve the material transition and cavity mode. Follow both hybrid branches through detuning with linewidths and exchanged matter/light character consistent with common coupling | Compare weak coupling, independent lines, interference and empty-cavity response. A fixed two-peak spectrum is ambiguous. [Detuning example](https://www.nature.com/articles/s41467-021-24764-8) and [scattering ambiguity](https://pmc.ncbi.nlm.nih.gov/articles/PMC7679155/) |

A minimal retarded inverse response in frequency units uses diagonal
entries $\omega-\omega_c+i\kappa/2$ and $\omega-\omega_X+i\gamma/2$
and off-diagonal entries $-g$. At zero detuning the real pole separation
is $2\operatorname{Re}\sqrt{g^2-(\kappa-\gamma)^2/16}$. A nonzero
separation alone need not be resolvable against the widths. Fit the
measured channels, including background and resolution, and predict new
detunings. Classical coupled linear oscillators can have the same poles.
Nonclassical light statistics require a separate measurement.

**An ambiguity with an exact prediction.** In the lossless toy model set
the material frequency to zero as a reference and measure frequency
in units of $g>0$. At zero detuning, hybrid poles at $-1,+1$ fit
the same line positions as two independent fixed resonances. Move only
the cavity frequency to $3/2$. Solving $\omega(\omega-3/2)=1$ predicts
$-1/2,2$. The upper mode now has photon weight $4/5$ and the lower
$1/5$, from normalizing the two eigenvectors. The fixed doublet stays
at $-1,+1$. This test distinguishes these two models. Other mechanisms
can shift both lines, so track the whole sweep and use independent
controls on the bare frequencies. Measured peak heights also depend
on excitation and collection.

## 4. What changes at the field-theory level?

The electrochemical potential is a thermodynamic quantity. In a
microscopic description choose charged matter, electromagnetic fields
and a medium, specify boundaries and reservoirs, and derive a coarse
free energy or nonequilibrium response. Consistency requires the total
electric current to obey charge continuity. For a gauge-invariant
electromagnetic response the full polarization tensor obeys
$q_\mu\Pi^{\mu\nu}=0$ in translation-invariant notation, including
necessary [contact terms](https://courses.physics.ucsd.edu/2020/Spring/physics239/LECTURES/CONDMAT.pdf#page=504). Total energy exchange must include the medium,
fields and drive. Neither identity identifies an excitation.

Static density redistribution probes a one-body expectation. Excitons
involve a correlated electron–hole response, for example a
[Bethe–Salpeter description](https://etsf.polytechnique.fr/exc/BSE_cond-mat.html)
with screened attraction. Coupling that material response to a propagating
optical field can produce hybrid poles. To justify adding such a mode
to an electrofluidic model, identify the material degrees of freedom,
measure a discriminating response at their energy and length scales,
compare the damping and coupling times, then predict an additional
measurable effect on transport beyond classical electrodiffusion.
Neither a neural current hotspot nor a fitted conservation equation
provides that evidence.
