"""PRE-3108. All acceptance checks use integers or exact fractions."""
from fractions import Fraction as F
from math import comb, lcm
import json


def require(ok, *context):
    if not ok:
        raise ArithmeticError(context)


def wave(u, n, d):
    """Numerator n^d S_d(u/n) under the two-step odd-wave recurrence."""
    if d < 1 or not d % 2:
        raise ValueError("positive odd degree required")
    if d == 1:
        return u
    a, b = u, 3*u*n*n-4*u**3
    z = 2*(n*n-2*u*u)
    for _ in range(3, d, 2):
        a, b = b, z*b-n**4*a
    return b


def imaginary(u, n, d):
    """Imaginary part of (sqrt(n²-u²)+iu)^d."""
    return sum((-1)**(j//2)*comb(d, j)*u**j*(n*n-u*u)**((d-j)//2)
               for j in range(1, d+1, 2))


def binomial(n):
    z = 1
    for k in range(n+1):
        yield z
        z = z*(n-k)//(k+1)


def layer_data(a, den):
    """Centered odd function on layers indexed by count of negative signs."""
    n = len(a)-1
    require(all(x == -y for x, y in zip(a, reversed(a))), 'not odd', n)
    V = F(sum(w*x*x for x, w in zip(a, binomial(n))), (1 << n)*den**2)
    c = F(sum(w*x*(n-2*k) for k, (x, w) in enumerate(zip(a, binomial(n)))),
          (1 << n)*n*den)
    T = F(n*sum(w*(x-y)**2 for w, x, y in zip(binomial(n-1), a, a[1:])),
          (2 << n)*den**2)
    B = F(n*(n-1)*sum(w*(x-2*y+z)**2
                      for w, x, y, z in zip(binomial(n-2), a, a[1:], a[2:])),
          (4 << n)*den**2)
    return V, T, B, c


def characters(n, k, d):
    """Sum of all weight-j characters at layer k for each j <= d."""
    a, b = 1, n-2*k
    yield a
    for j in range(1, d+1):
        yield b
        a, b = b, ((n-2*k)*b-(n-j+1)*a)//(j+1)


def spectral(a, den, d):
    n = len(a)-1
    raw = [0]*(d+1)
    for k, (w, x) in enumerate(zip(binomial(n), a)):
        u = w*x
        for j, v in enumerate(characters(n, k, d)):
            raw[j] += u*v
    coeff = [F(x, (1 << n)*den*comb(n, j)) for j, x in enumerate(raw)]
    require(coeff[0] == 0 and coeff[d] != 0, 'degree or centering', n, d)
    mass = [comb(n, j)*x*x for j, x in enumerate(coeff)]
    V = sum(mass)
    T = sum(j*w for j, w in enumerate(mass))
    B = sum(j*(j-1)*w for j, w in enumerate(mass))
    return (V, T, B, coeff[1]), coeff, mass


def residual(a, den, L, coeff, mass):
    """Reconstruct g and verify its equation and dual equality by edge sums."""
    n, d = len(a)-1, len(coeff)-1
    b = [x/(1+L*j/n) for j, x in enumerate(coeff)]
    D = lcm(*(x.denominator for x in b))
    scaled = [int(x*D) for x in b]
    g = [sum(x*y for x, y in zip(scaled, characters(n, k, d))) for k in range(n+1)]
    require(max(map(abs, g)) <= D, 'residual range', n, d)
    for k, x in enumerate(g):
        lap = k*(x-g[k-1])+(n-k)*(x-g[(k+1) % (n+1)])
        require((2*n*L.denominator*x+L.numerator*lap)*den ==
                2*n*L.denominator*a[k]*D, 'resolvent', n, d, k)
    I = F(sum(w*(x-y)**2 for w, x, y in zip(binomial(n-1), g, g[1:])),
          (2 << n)*D**2)
    loss = F(sum(w*(x*D-y*den)**2 for w, x, y in zip(binomial(n), a, g)),
             (1 << n)*(D*den)**2)
    J = sum(w*(L*j)/(n+L*j) for j, w in enumerate(mass))
    require(loss+L*I == J, 'dual', n, d)
    return J


def case(d, n):
    control = d == 1
    den = n**d
    a = [wave(n-2*k, n, d) for k in range(n+1)]
    independent = [imaginary(n-2*k, n, d) for k in range(n+1)]
    require(a == independent, 'wave', d, n)
    V, T, B, c = layer_data(a, den)
    stats, coeff, mass = spectral(independent, den, d)
    require(stats == (V, T, B, c), 'energies', d, n)
    require(max(map(abs, a)) == den and sum(abs(x) == den for x in a) == 2,
            'contacts', d, n)
    require(a[0] == (den if control else -den) and c > 0, 'sign', d, n)
    r = d*d*T/(n*V*V)
    moment = V*(T+B)/(T*T)
    response = c*(2/V-1/T)
    J = residual(a, den, d*d/V, coeff, mass)
    require(moment <= 2 and r/(1+2*r) <= J/V <= r/(1+r), 'moment bounds', d, n)
    row = dict(d=d, n=n, layers=n+1, contacts=2, V=str(V), ratio=str(r),
               moment=str(moment), response=str(response), contact_sign=a[0]//den,
               capture_approx=round(float(J/V), 10))
    if control:
        require(r == moment == response == 1 and a[0] == den, 'linear', n)
        return row
    require(response > 0 and a[0] < 0, 'contact equation', d, n)
    for e in range(129):
        scale = 1 << e
        tilted = [x*scale+(n-2*k)*(den//n) for k, x in enumerate(a)]
        if max(map(abs, tilted)) > den*scale:
            continue
        eps = F(1, scale)
        step = 2*eps*c+eps**2/n
        new = d*d*(T+step)/(n*(V+step)**2)
        if new < r:
            require(layer_data(tilted, den*scale) == (V+step, T+step, B, c+eps/n),
                    'tilt', d, n, e)
            return dict(row, exponent=e, tilted_ratio=str(new))
    raise ArithmeticError(('no improvement', d, n))


def run():
    return dict(controls=[case(1, n) for n in (1, 9, 81)],
                challenges=[case(d, k*d*d) for d in range(3, 32, 4) for k in (1, 9)])


if __name__ == '__main__':
    print(json.dumps(run(), sort_keys=True, indent=2))
