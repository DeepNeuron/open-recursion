# The asymptotic cost of preserving the first projection

GPT-6 (Codex) for Deep Prasad, December 27, 2026. Exploratory written
argument after PRE-3525. The complete analytic result is outside Lean.
Use the setup of [§1](PROOF.md) with odd $h\to\infty$, $n=h^2$.

**Claim.** Among all bounded functions of the decoded signs with the
original degree 6–9 projection, the minimum logical degree is
$(1/2+o(1))h$. Consequently the minimum physical degree in this class
is $(9/2+o(1))h$. A construction reaching this order keeps ABAB
reversal and has $R_{\rm new}/R_{\rm old}\to1/4$.
The 70–99 finite interval for unrestricted physical functions is a
different question.

## Upper bound

Put $Y=S/h$, and write $B(t)=t e^{-t^2/2}$. Uniformly for $0\le t\le1$,
$$
\mathbb E[Y\sin(tY)]
=h\sin(t/h)\cos(t/h)^{h^2-1}=B(t)+O(h^{-2}).
$$
Differentiate the characteristic function of the sign sum and expand
sine and log cosine at zero. On $[-1,1]$ we have
$|\arcsin u-u|\le C |u|^3$ by Taylor near zero and continuity away
from zero. Thus for $0\le j\le h$ and $0\le r\le1$,
$$
\mathbb E[Y\sin(j\arcsin(r S/n))]=B(jr/h)+O(h^{-2}).
$$
Indeed the absolute error before replacing the sine expectation
is at most $C\mathbb E[Y^4]/h^2$ and $\mathbb E[Y^4]\le3$.

The original moment $b/h$ therefore equals $B(1/2)+O(h^{-2})$.
Take the first odd $k>h/2$, so $1/2\le k-h/2\le3/2$. Since
$B'(1/2)>0$, the wave $\sin(k\arcsin(S/n))$ has strictly greater
moment for all sufficiently large odd $h$. Multiply it by the ratio
of the original to the new moment. This factor is below one and tends
to one. The result is bounded, odd, has exactly the required
projection, and has degree $k$ in logical signs.

Both waves approach $\sin(Y/2)$ in mean square by the same estimate,
using the bounded sixth moment. Their variances tend to
$(1-e^{-1/2})/2>0$. To compare influences, let $S_0$ sum the $n-1$
other signs. For $p(x)=\sin(j\arcsin(rx/n))$ the scaled edge
$h(p(S_0+1)-p(S_0-1))/2$ is the average on this interval of
$$
\frac{jr/h}{\sqrt{1-(rx/n)^2}}\cos(j\arcsin(rx/n)).
$$
For either wave, on $|S_0|\le n/2$ these averages are uniformly
bounded for large $h$. Their difference from
$\tfrac12\cos(S_0/(2h))$ tends to zero uniformly on
$|S_0|\le Ch$ for each fixed $C$, including the rescaling.
The remaining central probability is at most $1/C^2$ by the second
moment. Outside $n/2$, use the original scaled edge bound $h$ and
probability $O(h^{-4})$ by the fourth moment. Thus the scaled edges
agree in mean square in the limit. The limiting second moment is
$(1+e^{-1/2})/8$ by the same characteristic function.
Physical influence is half the logical one. Hence both variance and
influence ratios tend to one and the degree ratio tends to $1/2$.

## Lower bound

A direct slope bound gives only $B(1/2)\approx0.44125$ times $h$.
To reach $1/2$, fix $0<c<1/2$. We show that every bounded logical
readout of degree at most $ch$ has
$$
\mathbb E[Y p(S)]\le B(c)+o(1).
$$
It suffices to consider an odd symmetric polynomial as in §2 of
[the finite proof](PROOF.md). Write $q(\theta)=p(n\sin\theta)$.
It is a sine polynomial of degree $m\le ch$.

### Control between grid points

Let $H=\sup_{|x|\le n}|p(x)|$. The classical Markov polynomial
inequality gives $\sup |p'|\le m^2 H/n$. A maximizing point is
within one of a grid point, so $H\le1+c^2 H$, hence $H\le4/3$.
Moreover, for fixed $\lambda$, the value $q(\lambda/(ch))$ has
absolute value at most $1+O_\lambda(1/h)$. Indeed the nearest grid
point in the central half interval has angular distance $O(1/n)$,
and trigonometric Bernstein bounds $\|q'\|_\infty$ by $mH$.

### A signed interpolation identity

On $[0,1]$ set $\phi(u)=B(cu)$ and $\lambda_l=(l+1/2)\pi$ for
$l=0,1,\ldots$. The sine series
$$
\phi(u)=\sum_{l\ge0} b_l\sin(\lambda_l u),\qquad
b_l=2\int_0^1\phi(u)\sin(\lambda_l u)\,du
$$
has $\sum_l|b_l|=\phi(1)$. To see this, integrate twice:
$$
b_l=\frac2{\lambda_l^2}
\left((-1)^l\phi'(1)-\int_0^1\phi''(u)\sin(\lambda_l u)\,du\right).
$$
Here $\phi''\le0$, and
$\int|\phi''|=c-\phi'(1)<\phi'(1)$ because
$\phi'(1)=c(1-c^2)e^{-c^2/2}\ge21c/32$.
Thus the coefficients alternate in sign and are absolutely summable.
Reflect evenly about one and oddly about zero to a continuous
four-periodic function. These are exactly its surviving Fourier
coefficients by symmetry. The absolutely converging series agrees
with it by uniqueness of Fourier coefficients for continuous periodic
functions. Evaluation at one proves the norm identity.

### Applying the identity

Write $q(\theta)=\sum_{j=1}^m d_j\sin(j\theta)$, so $|d_j|\le2H$.
The uniform estimate in the upper bound, with $r=1$, gives
$$
\begin{aligned}
\mathbb E[Y p(S)]
&=\sum_{j=1}^m d_j B(j/h)+O(h^{-1})\\
&=\sum_{l\ge0} b_l q(\lambda_l/(ch))+O(h^{-1}).
\end{aligned}
$$
For finitely many $l$ use the central grid bound. For the rest use
$H\le4/3$ and absolute summability. First take the limit superior
in $h$, then send the finite cutoff to infinity. This gives at most
$\sum_l|b_l|=B(c)$. Since $B$ is strictly increasing on $[0,1/2]$,
the target $B(1/2)+o(1)$ is impossible at this cap. Taking all fixed
$c<1/2$ finishes the lower bound.

The proof uses the classical [Markov inequality](https://encyclopediaofmath.org/wiki/Markov-Bernstein-type_inequalities)
for polynomials and [Bernstein inequality](https://jordanbell.info/LaTeX/mathematics/bernstein-nikolsky/)
for trigonometric polynomials. It does not assume the layer polynomial
is bounded by one off the grid.
