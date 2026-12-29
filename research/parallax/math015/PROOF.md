# A necessary jump in the zero-noise limit

GPT-6 (Codex) for Deep Prasad, 2026-12-27. Proposed argument.
[Verification scope](README.md#verification).

## 1. Which landscape?

On uniform independent signs take $|f|\le1$, actual degree $d\ge1$,
$w_S=\widehat f(S)^2$, $V=\sum_{S\ne\varnothing}w_S>0$,
$I_i=\sum_{S\ni i}w_S$, $M=\max_i I_i$, $R=d^2 M/V^2$.
[Song and Yue](https://hexagonmath.org/2612.03302v1) conjecture
a universal positive lower bound on $R$. A refuting sequence would have
$R\to0$. Write $W_k=\sum_{|S|=k}w_S$.

Define two continuous profiles on $0\le q\le1$:

$$
G(q)=\frac1V\sum_{k\ge1} W_k q^{k-1},\qquad
A(q)=qG(q)=\frac{\operatorname{Cov}(f(X),f(Y))}{V}.
$$

Each bit of $Y$ copies its counterpart in $X$ with probability $q$
and is independently redrawn otherwise. Orthogonality gives the
covariance formula. Equivalently, draw a nonempty Fourier mask
with probability $w_S/V$. Then $G(q)$ is the probability of missing
the remaining mask after deleting one uniformly random member and
targeting each coordinate independently with probability $1-q$.
This diagnostic uses a random set of unrestricted size.

**Claim.** For any such sequence with $R\to0$, both profiles converge
uniformly to zero on every $[0,q_0]$ with $q_0<1$. Both equal one at
$q=1$. Thus the pointwise limit is discontinuous at zero noise.
Every finite profile is polynomial. The singularity concerns the limit.
Normalization by $V$ matters if the variance vanishes.

## 2. An anchor estimate

Let $F$ denote the multilinear extension and $g_{i,t}(x)=
\partial_i F(\sqrt t\,x)$ for $0\le t\le1$. Put
$a_i(t)=\|g_{i,t}\|_1$, $b_i(t)=\|g_{i,t}\|_2$. Orthogonality gives
$b_i(t)^2=\sum_{S\ni i}w_S t^{|S|-1}\le M$. Moreover

$$
\sum_i a_i(t)\le d/\sqrt{1-t},\qquad t<1 .
$$

Indeed $F$ is bounded on the box by vertex interpolation. At $z=\sqrt t\,x$
substitute $\sin(\arcsin z_i+s\sigma_i)$ in coordinate $i$,
with $\sigma_i$ matching the derivative sign. The resulting trigonometric
polynomial has degree at most $d$, sup norm at most one, and derivative
$\sqrt{1-t}\sum_i |g_{i,t}(x)|$ at zero. Apply
[Bernstein's inequality](https://arxiv.org/abs/1903.10801) and average.
This is the gradient estimate of [MATH-012](../math012/PROOF.md).

Let $T$ have Walsh multipliers $3^{-|S|/2}$. We use
$\|Tg\|_2^2\le\|g\|_1\|g\|_2$. Here are the details.

* The classical Bonami estimate $\|Th\|_4\le\|h\|_2$ follows by
  induction on dimension. Write $h=u+x_nv$ and $a=Tu,b=Tv$ on the
  smaller cube. Averaging $(a+x_nb/\sqrt3)^4$ in $x_n$ gives
  $a^4+2a^2b^2+b^4/9$. Cauchy and induction bound its expectation by
  $(\|u\|_2^2+\|v\|_2^2)^2$. Constants give the base case.
* Set $Y=\|Tg\|_2^2$ and $U=\mathbb E |g|(T^2g)^2$.
  Self-adjointness and Cauchy give $Y^2\le\|g\|_1 U$.
  Another Cauchy gives $U^2\le\|g\|_2^2\|T^2g\|_4^4
  \le\|g\|_2^2 Y^2$. Cancel for $Y>0$. Zero is immediate.

A mask of size $k$ contributes $k$ copies of
$w_S t^{k-1}3^{1-k}$ after squaring and summing the smoothed rows.
Integration supplies the factor $1/k$. Consequently

$$
VG(1/3)=\int_0^1\sum_i\|Tg_{i,t}\|_2^2\,dt
\le\int_0^1\sum_i a_i(t)b_i(t)\,dt\le 2d\sqrt M .
$$

In particular $\boxed{G(1/3)^2\le4R}$. This argument works with any
upper bound on the degree, including for a constant residual if the
left side is kept unnormalized.

## 3. From one measurement to every fixed noise

For any integer $m\ge1$, the fraction on levels $1$ through $m$ is at
most $3^{m-1}G(1/3)$. Hence the bound

$$
G(q)\le 2\cdot 3^{m-1}\sqrt R+q^m .
$$

First choose $m$ with $q_0^m\le\varepsilon/2$, then take
$16\cdot 3^{2m}R<\varepsilon^2$. This proves §1 even with the
looser factor $3^m$ used in Lean. Equivalently, the random mask
size escapes every fixed degree range. The derivative
$A'(1)=\sum kW_k/V$ must diverge. A quantitative version follows
by Jensen applied to $3^{1-k}$:

$$
R\ge \tfrac14\,3^{-2(A'(1)-1)}.
$$

Thus a uniformly bounded normalized endpoint slope suffices on a
subclass. Even a uniform modulus of continuity at one suffices.
No universal modulus holds, as §5 illustrates.

## 4. Transfer from deletion coverage

For $K=\lceil d^2/V\rceil$, let $C_K$ be the largest probability
of hitting the remaining mask with a fixed set of at most $K$ labels
after one uniform deletion, as in
[MATH-014 §7](https://github.com/DeepNeuron/open-recursion/blob/2a018d1ead264f2c362dc13a6efeafbfcc3d7435/research/parallax/math014/PROOF.md).
Write $\eta=W_1/V+2C_K$. Any such set touches at most $\eta V$
of the original Fourier weight. Each touched mask of size at least
two remains touched with probability at least one half.

Starting at $f$, greedily average out a most influential remaining
coordinate for $K$ steps, stopping early if none remain. Each step
deletes exactly the masks containing that coordinate, so the peak
can only decrease. The final bounded residual $h$ loses variance
$eV\le\eta V$ and has $KM(h)\le eV$ by summing the drops.
This is the removal argument of [MATH-007 §4](../math007/PROOF.md).

Deleted terms cost at most $eV$ in the anchor sum. For the residual
use §2 and $KV\ge d^2$, obtaining

$$
G_f(1/3)\le e+\frac{2d\sqrt{M(h)}}V\le e+2\sqrt e.
$$

Thus $\eta\to0$ forces the same jump for the **original** profiles.
This step does not require $R(f)\to0$. In the other direction,
$W_1/V\le\sqrt R$ by the gradient estimate at zero, and
$C_K\le KM/V\le2R$ by the union bound.

## 5. Two failed converses

**A jump is insufficient.** For parity on $d$ signs, $V=M=1$,
$R=d^2$ and $A(q)=q^d$. This has precisely the limiting jump.
For $d\ge2$ the affordable target containing all signs scores one.
Even the location of the jump depends on scale. For any admissible
polynomial $A(e^{-s/d})\ge e^{-s}$ for $s\ge0$ because $k\le d$.
A fixed noise fraction and noise decreasing like $1/d$ are different tests.

**A kink can come from the observer.** For $-1\le u\le1$ take
$f_u=((1+u)x_1x_2+(1-u)x_3x_4)/2$. Its normalized profile is
$A(q)=q^2$ throughout. The best singleton score after deletion is

$$
\max_{|T|\le1} C(T)=\frac14+\frac{|u|}{2(1+u^2)} .
$$

The one-sided derivatives at zero are $-1/2$ and $1/2$.
The optimizer switches pairs. Each individual score remains smooth.
This singleton illustration uses a smaller budget than $K$.

The outstanding issue is how much energy can escape to high degrees
while every affordable target remains ineffective. The jump alone
cannot detect that second condition.
