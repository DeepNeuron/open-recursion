"""Independent coordinates and mutation controls for the MATH-027 certificates."""
from fractions import Fraction as Q
from itertools import product
import json
from math import comb
from pathlib import Path
import importlib.util

import pytest

HERE = Path(__file__).resolve().parents[1]/'research/parallax/math027'
spec = importlib.util.spec_from_file_location('adaptive', HERE/'audit.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
phase = m.phase


def test_replay_and_previous_control():
    report = m.run()
    assert json.loads(json.dumps(report, default=m.a.display)) == json.loads(
        (HERE/'panel.json').read_text())
    old = m.a.certificate('coefficients', 11, 4, 91)
    assert report['cubic']['ratio'] < report['sextic']['ratio'] < old['ratio']
    assert 0 < report['cubic']['disagreement'] < report['sextic']['disagreement']
    assert report['sextic']['maximum'] < report['cubic']['maximum'] < 1


@pytest.mark.parametrize('count,at', [(3, (226, -37, 123)), (6, (316, 45, 311))])
def test_reversal_and_full_moments(count, at):
    p, d = m.routing(count)
    assert d == 441**21*10**8
    for u, v, t in (at, (1, 0, 441), (0, 441, -441), (-20, 17, -1)):
        assert m.a.value(p, u, v, t) == -m.a.value(p, -u, -v, t)
    # Direct integration over two independent fair sign sums at each count.
    moments = []
    for n in range(442):
        vals = [0]*13
        for i in range(n+1):
            mass = comb(n, i)
            for k in range(0, 13, 2):
                vals[k] += mass*(n-2*i)**k
        moments.append(vals)
    for r in [0, 1]:
        total = sum(comb(441, n)*sum(c*moments[n][i+r]*moments[441-n][j+1-r]*
                                     (2*n-441)**k for (i, j, k), c in p.items())
                    for n in range(442))
        assert 2*total == 441*m.a.A*4**441*d


def test_mutate_evaluation_and_contrast(tmp_path, monkeypatch):
    monkeypatch.setattr(m, 'HERE', tmp_path)
    lines = (HERE/'cap88.txt').read_text().splitlines()
    for row, column, delta in [(0, 0, 10**96), (1, 0, 1), (2, 3, 10**80)]:
        changed = lines.copy()
        data = list(map(int, changed[row].split()))
        data[column] += delta
        changed[row] = ' '.join(map(str, data))
        (tmp_path/'cap88.txt').write_text('\n'.join(changed))
        with pytest.raises(AssertionError):
            m.dual('cap88', 88, 6)


def test_phase_coefficients_independent_binomial():
    for line in (HERE/'phase.txt').read_text().splitlines():
        x, y, *_ = map(int, line.split())
        for k in range(14):
            z = tuple(sum(comb(k, l)*x**(k-l)*y**l*(-1)**(l//2)
                          for l in range(r, k+1, 2)) for r in [0, 1])
            assert phase.power(x, y, k) == z
    # Coefficient of the 11th mode in cos(phi)^12 * Re(z exp(i phi)).
    # Either the marked block is conjugated or one of the other twelve is.
    z = 3+4j
    terms = [z if bits[-1] == 1 else z.conjugate()
             for bits in product([-1, 1], repeat=13) if sum(bits) == 11]
    assert sum(terms) == 12*z + z.conjugate() != 13*z
    assert phase.obstruction()['slope_ceiling'] < Q(9269, 1000)


def test_mutate_phase(tmp_path, monkeypatch):
    monkeypatch.setattr(phase, 'HERE', tmp_path)
    rows = (HERE/'phase.txt').read_text().splitlines()
    for col, delta in [(0, 10**6), (1, -1), (4, 10**65)]:
        data = list(map(int, rows[0].split()))
        data[col] += delta
        (tmp_path/'phase.txt').write_text(' '.join(map(str, data))+'\n'+'\n'.join(rows[1:]))
        with pytest.raises(AssertionError):
            phase.obstruction()


def test_first_excluded_terms():
    assert (5, 6, 0) not in m.basis(88) and (5, 6, 0) in m.basis(89)
    assert (5, 2, 3) in m.basis(89) - m.basis(89, 2)
    assert 6*13+2 == 80  # quadratic marked pattern enters
    assert 6*11+14 == 80  # z^14 escapes the 32-equation certificate
    assert 6*15 > 89


def test_small_cube_permutation_reduction():
    # Explicitly recover the three aggregate variables from the four populations.
    for counts in product(range(5), repeat=4):
        a, b, c, d = counts
        n, u, v, t = a+b+c+d, a-b, c-d, a+b-c-d
        assert (n+t+2*u, n+t-2*u, n-t+2*v, n-t-2*v) == tuple(4*x for x in counts)
