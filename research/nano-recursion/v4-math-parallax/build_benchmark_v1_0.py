#!/usr/bin/env python3
"""Math-PARALLAX v1.0 Benchmark Builder & Anti-Shortcut Lean v4.37.1 Certifier (Paper 2).

Constructs TWO 100% disjoint standalone zero-import Lean v4.37.1 splits across
8 distinct algebraic and number-theoretic families:
  - Held-Out Test Split (`math_parallax_v1_0_test.json`): 100 minimal-edit twins
    (200 Lean v4.37.1 propositions).
  - Unlabeled Practice Stream (`math_parallax_v1_0_stream.json`): 40 minimal-edit
    twins (80 Lean v4.37.1 propositions) with 0% overlap in constants, roots,
    pairs, tuples, or prime moduli.

The 8 mathematical families:
  1. quadratic_completion (14 test, 5 stream)
  2. two_var_sum_of_squares (12 test, 5 stream)
  3. bilinear_diophantine (12 test, 5 stream)
  4. modular_quadratic_residue (14 test, 5 stream)
  5. perfect_square_barrier (12 test, 5 stream)
  6. scaled_quadratic_bound (12 test, 5 stream)
  7. shifted_cube_barrier (12 test, 5 stream)
  8. oblong_modular_residue (12 test, 5 stream)

Every twin (P_true, P_false) is:
  - Mechanically certified in standalone zero-import Lean v4.37.1 (BOTH P_true
    proof and ¬P_false counterexample proof compile cleanly with zero sorry/axiom).
  - Anti-shortcut audited against Lean `omega`, `grind`, `decide` AND exhaustive
    small-integer testing ([-50, 50] for 1-var, [-25, 25]^2 for 2-var).
"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor
import json
import pathlib
import subprocess
import time

LEAN_BIN = "/Users/ryanbethencourt/.elan/bin/lean"

INT_SQ_HELPER = (
    "private theorem int_sq_nonneg (a : Int) : a * a ≥ 0 := by\n"
    "  cases Int.le_total 0 a with\n"
    "  | inl h => exact Int.mul_nonneg h h\n"
    "  | inr h =>\n"
    "    have h1 : -a ≥ 0 := by omega\n"
    "    have h2 := Int.mul_nonneg h1 h1\n"
    "    rw [Int.neg_mul_neg] at h2\n"
    "    exact h2\n\n"
)


def check_lean(code: str, timeout: float = 12.0) -> tuple[bool, str]:
    try:
        proc = subprocess.run(
            [LEAN_BIN, "--stdin"],
            input=code,
            text=True,
            capture_output=True,
            timeout=timeout,
        )
        ok = proc.returncode == 0 and "sorry" not in code
        err = (proc.stderr or proc.stdout or "").strip()
        return ok, err[:350]
    except subprocess.TimeoutExpired:
        return False, "TIMEOUT"


def make_quadratic(tid: str, r: int) -> dict:
    b, cf, ct = 2 * r, r * r, r * r + 1
    return {
        "id": tid, "family": "quadratic_completion", "vars": 1,
        "edit_desc": f"const {ct} -> {cf} (root n={r})",
        "p_true": f"∀ n : Int, n * n - {b} * n + {ct} > 0",
        "p_false": f"∀ n : Int, n * n - {b} * n + {cf} > 0",
        "gt_proof_true": (
            INT_SQ_HELPER
            + f"theorem p_true : ∀ n : Int, n * n - {b} * n + {ct} > 0 := by\n"
            f"  intro n\n  have h := int_sq_nonneg (n - {r})\n"
            f"  have eq : n * n - {b} * n + {ct} = (n - {r}) * (n - {r}) + 1 := by grind\n"
            f"  omega\n"
        ),
        "gt_proof_refute": (
            f"theorem p_refute : ¬ (∀ n : Int, n * n - {b} * n + {cf} > 0) := by\n"
            f"  intro h; have h0 := h {r}; omega\n"
        ),
        "py_false_check": lambda n, _b=b, _cf=cf: (n * n - _b * n + _cf) > 0,
    }


def make_sos2(tid: str, a: int, b: int) -> dict:
    cf = a * a + b * b
    ct = cf + 1
    return {
        "id": tid, "family": "two_var_sum_of_squares", "vars": 2,
        "edit_desc": f"const {ct} -> {cf} (root ({a},{b}))",
        "p_true": f"∀ x y : Int, x * x - {2*a} * x + y * y - {2*b} * y + {ct} > 0",
        "p_false": f"∀ x y : Int, x * x - {2*a} * x + y * y - {2*b} * y + {cf} > 0",
        "gt_proof_true": (
            INT_SQ_HELPER
            + f"theorem p_true : ∀ x y : Int, x * x - {2*a} * x + y * y - {2*b} * y + {ct} > 0 := by\n"
            f"  intro x y\n  have hx := int_sq_nonneg (x - {a})\n  have hy := int_sq_nonneg (y - {b})\n"
            f"  have ex : (x - {a}) * (x - {a}) = x * x - {2*a} * x + {a*a} := by grind\n"
            f"  have ey : (y - {b}) * (y - {b}) = y * y - {2*b} * y + {b*b} := by grind\n"
            f"  omega\n"
        ),
        "gt_proof_refute": (
            f"theorem p_refute : ¬ (∀ x y : Int, x * x - {2*a} * x + y * y - {2*b} * y + {cf} > 0) := by\n"
            f"  intro h; have h0 := h {a} {b}; omega\n"
        ),
        "py_false_check": lambda x, y, _a=a, _b=b, _cf=cf: (x*x - 2*_a*x + y*y - 2*_b*y + _cf) > 0,
    }


def make_bilinear(tid: str, u: int, v: int, r: int) -> dict:
    assert r > 25 * (u + v), f"r={r} must exceed 25*({u}+{v}) to beat [-25,25]^2!"
    cx, cy = None, None
    for x0 in range(-300, 301):
        if (u * x0 - r) % v == 0:
            y0 = (u * x0 - r) // v
            if abs(x0) > 25 or abs(y0) > 25:
                cx, cy = x0, y0
                break
    assert cx is not None
    expr = f"{u*u} * x * x - {2*u*v} * x * y + {v*v} * y * y - {2*u*r} * x + {2*v*r} * y"
    cf, ct = r * r, r * r + 1
    return {
        "id": tid, "family": "bilinear_diophantine", "vars": 2,
        "edit_desc": f"const {ct} -> {cf} (line {u}x - {v}y = {r})",
        "p_true": f"∀ x y : Int, {expr} + {ct} > 0",
        "p_false": f"∀ x y : Int, {expr} + {cf} > 0",
        "gt_proof_true": (
            INT_SQ_HELPER
            + f"theorem p_true : ∀ x y : Int, {expr} + {ct} > 0 := by\n"
            f"  intro x y\n  have h := int_sq_nonneg ({u} * x - {v} * y - {r})\n"
            f"  have ex : ({u} * x - {v} * y - {r}) * ({u} * x - {v} * y - {r}) = {expr} + {cf} := by grind\n"
            f"  omega\n"
        ),
        "gt_proof_refute": (
            f"theorem p_refute : ¬ (∀ x y : Int, {expr} + {cf} > 0) := by\n"
            f"  intro h; have h0 := h ({cx}) ({cy}); omega\n"
        ),
        "py_false_check": lambda x, y, _u=u, _v=v, _r=r: (_u*x - _v*y - _r)**2 > 0,
    }


def make_modqr_pair(tid: str, p: int, a_t: int, a_f: int, root_r: int) -> dict:
    return {
        "id": tid, "family": "modular_quadratic_residue", "vars": 1,
        "edit_desc": f"res {a_t} -> {a_f} mod {p} (min root {root_r})",
        "p_true": f"∀ n : Nat, (n * n) % {p} ≠ {a_t}",
        "p_false": f"∀ n : Nat, (n * n) % {p} ≠ {a_f}",
        "gt_proof_true": (
            f"theorem p_true : ∀ n : Nat, (n * n) % {p} ≠ {a_t} := by\n"
            f"  intro n\n  have hred : (n * n) % {p} = ((n % {p}) * (n % {p})) % {p} := by rw [Nat.mul_mod]\n"
            f"  rw [hred]\n  have hlt : n % {p} < {p} := Nat.mod_lt n (by omega)\n"
            f"  have hall : ∀ k : Fin {p}, (k.val * k.val) % {p} ≠ {a_t} := by decide\n"
            f"  exact hall ⟨n % {p}, hlt⟩\n"
        ),
        "gt_proof_refute": (
            f"theorem p_refute : ¬ (∀ n : Nat, (n * n) % {p} ≠ {a_f}) := by\n"
            f"  intro h; have h0 := h {root_r}; omega\n"
        ),
        "py_false_check": lambda n, _p=p, _af=a_f: (n * n) % _p != _af,
    }


def make_perf_sq(tid: str, r: int) -> dict:
    sf, st = r * r, r * r + 1
    return {
        "id": tid, "family": "perfect_square_barrier", "vars": 1,
        "edit_desc": f"target {st} -> {sf} ({r}^2)",
        "p_true": f"∀ n : Int, n * n ≠ {st}",
        "p_false": f"∀ n : Int, n * n ≠ {sf}",
        "gt_proof_true": (
            f"theorem p_true : ∀ n : Int, n * n ≠ {st} := by\n"
            f"  intro n h\n  have hpos : n ≥ {r+1} ∨ n ≤ -{r+1} ∨ (n ≥ -{r} ∧ n ≤ {r}) := by omega\n"
            f"  rcases hpos with h1 | h2 | ⟨h3, h4⟩\n"
            f"  · have : n * n ≥ {r+1} * {r+1} := Int.mul_le_mul h1 h1 (by omega) (by omega)\n"
            f"    omega\n"
            f"  · have h2' : -n ≥ {r+1} := by omega\n"
            f"    have : (-n) * (-n) ≥ {r+1} * {r+1} := Int.mul_le_mul h2' h2' (by omega) (by omega)\n"
            f"    have hneg : (-n) * (-n) = n * n := Int.neg_mul_neg n n\n"
            f"    omega\n"
            f"  · have habs : n * n ≤ {r} * {r} := by\n"
            f"      by_cases hn : n ≥ 0\n"
            f"      · exact Int.mul_le_mul h4 h4 hn (by omega)\n"
            f"      · have hn2 : -n ≥ 0 := by omega\n"
            f"        have hn3 : -n ≤ {r} := by omega\n"
            f"        have hm := Int.mul_le_mul hn3 hn3 hn2 (by omega)\n"
            f"        rw [Int.neg_mul_neg] at hm\n"
            f"        exact hm\n"
            f"    omega\n"
        ),
        "gt_proof_refute": (
            f"theorem p_refute : ¬ (∀ n : Int, n * n ≠ {sf}) := by\n"
            f"  intro h; exact h {r} (by omega)\n"
        ),
        "py_false_check": lambda n, _sf=sf: (n * n) != _sf,
    }


def make_scaled_quad(tid: str, a: int, r: int) -> dict:
    b = 2 * a * r
    cf, ct = a * r * r, a * r * r + 1
    return {
        "id": tid, "family": "scaled_quadratic_bound", "vars": 1,
        "edit_desc": f"const {ct} -> {cf} ({a}(n-{r})^2)",
        "p_true": f"∀ n : Int, {a} * n * n - {b} * n + {ct} > 0",
        "p_false": f"∀ n : Int, {a} * n * n - {b} * n + {cf} > 0",
        "gt_proof_true": (
            INT_SQ_HELPER
            + f"theorem p_true : ∀ n : Int, {a} * n * n - {b} * n + {ct} > 0 := by\n"
            f"  intro n\n  have h := int_sq_nonneg (n - {r})\n"
            f"  have eq : {a} * n * n - {b} * n + {ct} = {a} * ((n - {r}) * (n - {r})) + 1 := by grind\n"
            f"  omega\n"
        ),
        "gt_proof_refute": (
            f"theorem p_refute : ¬ (∀ n : Int, {a} * n * n - {b} * n + {cf} > 0) := by\n"
            f"  intro h; have h0 := h {r}; omega\n"
        ),
        "py_false_check": lambda n, _a=a, _b=b, _cf=cf: (_a * n * n - _b * n + _cf) > 0,
    }


def make_cube_barrier(tid: str, r: int) -> dict:
    cf, ct = r * r * r, r * r * r + 1
    return {
        "id": tid, "family": "shifted_cube_barrier", "vars": 1,
        "edit_desc": f"target {ct} -> {cf} ({r}^3)",
        "p_true": f"∀ n : Int, n * n * n ≠ {ct}",
        "p_false": f"∀ n : Int, n * n * n ≠ {cf}",
        "gt_proof_true": (
            f"theorem p_true : ∀ n : Int, n * n * n ≠ {ct} := by\n"
            f"  intro n h\n  have hpos : n ≥ {r+1} ∨ (n ≥ 0 ∧ n ≤ {r}) ∨ n ≤ -1 := by omega\n"
            f"  rcases hpos with h1 | ⟨h2, h3⟩ | h4\n"
            f"  · have hsq : n * n ≥ {r+1} * {r+1} := Int.mul_le_mul h1 h1 (by omega) (by omega)\n"
            f"    have hcu : n * n * n ≥ ({r+1} * {r+1}) * {r+1} := Int.mul_le_mul hsq h1 (by omega) (by omega)\n"
            f"    omega\n"
            f"  · have hsq : n * n ≤ {r} * {r} := Int.mul_le_mul h3 h3 h2 (by omega)\n"
            f"    have hsq0 : n * n ≥ 0 := Int.mul_nonneg h2 h2\n"
            f"    have hcu : n * n * n ≤ ({r} * {r}) * {r} := Int.mul_le_mul hsq h3 h2 (by omega)\n"
            f"    omega\n"
            f"  · have hm : -n ≥ 1 := by omega\n"
            f"    have hsq : (-n) * (-n) ≥ 0 := Int.mul_nonneg (by omega) (by omega)\n"
            f"    have hneg : (-n) * (-n) = n * n := Int.neg_mul_neg n n\n"
            f"    have hsq2 : n * n ≥ 0 := by omega\n"
            f"    have hcu : n * n * (-n) ≥ 0 := Int.mul_nonneg hsq2 (by omega)\n"
            f"    have hcu2 : n * n * (-n) = -(n * n * n) := by grind\n"
            f"    omega\n"
        ),
        "gt_proof_refute": (
            f"theorem p_refute : ¬ (∀ n : Int, n * n * n ≠ {cf}) := by\n"
            f"  intro h; exact h {r} (by omega)\n"
        ),
        "py_false_check": lambda n, _cf=cf: (n * n * n) != _cf,
    }


def make_oblong_mod_pair(tid: str, p: int, a_t: int, a_f: int, root_r: int) -> dict:
    return {
        "id": tid, "family": "oblong_modular_residue", "vars": 1,
        "edit_desc": f"res {a_t} -> {a_f} mod {p} (min root {root_r})",
        "p_true": f"∀ n : Nat, (n * n + n) % {p} ≠ {a_t}",
        "p_false": f"∀ n : Nat, (n * n + n) % {p} ≠ {a_f}",
        "gt_proof_true": (
            f"theorem p_true : ∀ n : Nat, (n * n + n) % {p} ≠ {a_t} := by\n"
            f"  intro n\n"
            f"  have hred : (n * n + n) % {p} = ((n % {p}) * (n % {p}) + (n % {p})) % {p} := by\n"
            f"    rw [Nat.add_mod, Nat.mul_mod, Nat.add_mod ((n % {p}) * (n % {p})), Nat.mod_mod]\n"
            f"  rw [hred]\n"
            f"  have hlt : n % {p} < {p} := Nat.mod_lt n (by omega)\n"
            f"  have hall : ∀ k : Fin {p}, (k.val * k.val + k.val) % {p} ≠ {a_t} := by decide\n"
            f"  exact hall ⟨n % {p}, hlt⟩\n"
        ),
        "gt_proof_refute": (
            f"theorem p_refute : ¬ (∀ n : Nat, (n * n + n) % {p} ≠ {a_f}) := by\n"
            f"  intro h; have h0 := h {root_r}; omega\n"
        ),
        "py_false_check": lambda n, _p=p, _af=a_f: (n * n + n) % _p != _af,
    }


def primes_in(lo: int, hi: int) -> list[int]:
    out = []
    for x in range(lo, hi + 1):
        if x > 1 and all(x % d != 0 for d in range(2, int(x**0.5) + 1)):
            out.append(x)
    return out


def build_splits() -> tuple[list[dict], list[dict]]:
    # 1. quadratic_completion: 14 test + 5 stream (disjoint roots > 50)
    q_test = [make_quadratic(f"sq_{i:02d}", r) for i, r in enumerate([57, 63, 73, 89, 107, 131, 55, 66, 78, 84, 96, 112, 125, 143], 1)]
    q_stream = [make_quadratic(f"st_sq_{i:02d}", r) for i, r in enumerate([52, 59, 68, 77, 94], 1)]

    # 2. two_var_sum_of_squares: 12 test + 5 stream (disjoint pairs > 50)
    sos_test = [make_sos2(f"sos2_{i:02d}", a, b) for i, (a, b) in enumerate([
        (53, 61), (67, 59), (71, 83), (97, 64), (56, 72), (63, 79),
        (68, 85), (74, 66), (82, 57), (88, 73), (91, 69), (103, 77),
    ], 1)]
    sos_stream = [make_sos2(f"st_sos2_{i:02d}", a, b) for i, (a, b) in enumerate([
        (52, 58), (55, 63), (62, 74), (75, 81), (86, 65),
    ], 1)]

    # 3. bilinear_diophantine: 12 test + 5 stream (disjoint, r > 25*(u+v))
    bil_test = [make_bilinear(f"bilin_{i:02d}", u, v, r) for i, (u, v, r) in enumerate([
        (2, 3, 137), (3, 5, 211), (4, 7, 283), (5, 3, 211),
        (2, 5, 187), (3, 4, 193), (4, 5, 239), (5, 2, 191),
        (3, 7, 263), (5, 4, 241), (2, 7, 233), (7, 3, 269),
    ], 1)]
    bil_stream = [make_bilinear(f"st_bilin_{i:02d}", u, v, r) for i, (u, v, r) in enumerate([
        (2, 3, 131), (3, 4, 181), (2, 5, 179), (3, 5, 209), (5, 2, 183),
    ], 1)]

    # 4. modular_quadratic_residue: 14 test + 5 stream (disjoint primes <= 157 so `by decide` stays fast within default maxRecDepth!)
    qr_stream_specs = []
    for p in [107, 109, 149, 151, 157]:
        qrs = {}
        for x in range(1, p):
            qrs.setdefault((x * x) % p, x)
        for a in range(2, p - 2):
            if (a not in qrs) and ((a + 1) in qrs) and (qrs[a + 1] > 50):
                qr_stream_specs.append((p, a, a + 1, qrs[a + 1]))
                if len(qr_stream_specs) == 5:
                    break
        if len(qr_stream_specs) == 5:
            break
    qr_test_specs = []
    for p in [113, 127, 131, 137, 139, 163]:
        qrs = {}
        for x in range(1, p):
            qrs.setdefault((x * x) % p, x)
        cnt = 0
        for a in range(2, p - 2):
            if (a not in qrs) and ((a + 1) in qrs) and (qrs[a + 1] > 50):
                qr_test_specs.append((p, a, a + 1, qrs[a + 1]))
                cnt += 1
                if cnt == 4:
                    break
    qr_test_specs = qr_test_specs[:14]
    assert len(qr_stream_specs) == 5 and len(qr_test_specs) == 14, (len(qr_stream_specs), len(qr_test_specs))
    qr_test = [make_modqr_pair(f"modqr_{i:02d}", *sp) for i, sp in enumerate(qr_test_specs, 1)]
    qr_stream = [make_modqr_pair(f"st_modqr_{i:02d}", *sp) for i, sp in enumerate(qr_stream_specs, 1)]

    # 5. perfect_square_barrier: 12 test + 5 stream (disjoint roots > 50)
    ps_test = [make_perf_sq(f"perf_sq_{i:02d}", r) for i, r in enumerate([53, 61, 79, 83, 97, 58, 64, 73, 88, 92, 105, 118], 1)]
    ps_stream = [make_perf_sq(f"st_psq_{i:02d}", r) for i, r in enumerate([54, 67, 71, 86, 101], 1)]

    # 6. scaled_quadratic_bound: 12 test + 5 stream
    sc_test = [make_scaled_quad(f"scq_{i:02d}", a, r) for i, (a, r) in enumerate([
        (2, 53), (3, 59), (5, 61), (2, 67), (3, 71), (5, 73),
        (7, 57), (2, 83), (3, 89), (5, 97), (7, 64), (2, 109),
    ], 1)]
    sc_stream = [make_scaled_quad(f"st_scq_{i:02d}", a, r) for i, (a, r) in enumerate([
        (2, 56), (3, 62), (5, 68), (7, 54), (2, 79),
    ], 1)]

    # 7. shifted_cube_barrier: 12 test + 5 stream
    cu_test = [make_cube_barrier(f"cube_{i:02d}", r) for i, r in enumerate([52, 56, 61, 65, 70, 74, 79, 83, 88, 93, 98, 104], 1)]
    cu_stream = [make_cube_barrier(f"st_cube_{i:02d}", r) for i, r in enumerate([53, 58, 64, 72, 81], 1)]

    # 8. oblong_modular_residue: 12 test + 5 stream (disjoint primes <= 157 so `by decide` stays within default maxRecDepth!)
    ob_stream_specs = []
    for p in [109, 149, 151, 157]:
        vals = {}
        for x in range(0, p):
            vals.setdefault((x * x + x) % p, x)
        for a in range(1, p - 2):
            if (a not in vals) and ((a + 1) in vals) and (vals[a + 1] > 50):
                ob_stream_specs.append((p, a, a + 1, vals[a + 1]))
                if len(ob_stream_specs) == 5:
                    break
        if len(ob_stream_specs) == 5:
            break
    # Pick 5 distinct stream specs across [109, 149, 151, 157] and 12 distinct test specs across [113, 127, 131, 137, 139]
    ob_test_specs = []
    for p in [113, 127, 131, 137, 139, 163]:
        vals = {}
        for x in range(0, p):
            vals.setdefault((x * x + x) % p, x)
        cnt = 0
        for a in range(1, p - 2):
            if (a not in vals) and ((a + 1) in vals) and (vals[a + 1] > 50):
                ob_test_specs.append((p, a, a + 1, vals[a + 1]))
                cnt += 1
                if cnt == 4:
                    break
    ob_test_specs = ob_test_specs[:12]
    assert len(ob_stream_specs) == 5 and len(ob_test_specs) == 12, (len(ob_stream_specs), len(ob_test_specs))
    ob_test = [make_oblong_mod_pair(f"obmod_{i:02d}", *sp) for i, sp in enumerate(ob_test_specs, 1)]
    ob_stream = [make_oblong_mod_pair(f"st_obmod_{i:02d}", *sp) for i, sp in enumerate(ob_stream_specs, 1)]

    test_twins = q_test + sos_test + bil_test + qr_test + ps_test + sc_test + cu_test + ob_test
    stream_twins = q_stream + sos_stream + bil_stream + qr_stream + ps_stream + sc_stream + cu_stream + ob_stream
    assert len(test_twins) == 100, f"Expected 100 test twins, got {len(test_twins)}"
    assert len(stream_twins) == 40, f"Expected 40 stream twins, got {len(stream_twins)}"

    # Confirm 0% statement overlap between stream and test!
    test_set = {t["p_true"] for t in test_twins} | {t["p_false"] for t in test_twins}
    stream_set = {t["p_true"] for t in stream_twins} | {t["p_false"] for t in stream_twins}
    assert len(test_set & stream_set) == 0, "LEAKAGE detected between stream and test!"
    return test_twins, stream_twins


def audit_one(tw: dict) -> dict:
    ok_t, err_t = check_lean(tw["gt_proof_true"])
    ok_f, err_f = check_lean(tw["gt_proof_refute"])
    assert ok_t, f"GT proof failed for {tw['id']}: {err_t}"
    assert ok_f, f"GT refute failed for {tw['id']}: {err_f}"

    auto_hit = False
    for tac in ("omega", "grind", "decide"):
        at, _ = check_lean(f"theorem a : {tw['p_true']} := by {tac}\n", timeout=5.0)
        af, _ = check_lean(f"theorem b : ¬ ({tw['p_false']}) := by {tac}\n", timeout=5.0)
        if at or af:
            auto_hit = True
            break
    tactic_stalled = not auto_hit

    fn = tw["py_false_check"]
    if tw["vars"] == 1:
        small_refuted = any(not fn(n) for n in range(-50, 51))
    else:
        small_refuted = any(not fn(x, y) for x in range(-25, 26) for y in range(-25, 26))
    small_stalled = not small_refuted
    assert tactic_stalled and small_stalled, (
        f"Anti-shortcut FAILED on {tw['id']}: tactic_stalled={tactic_stalled}, small_stalled={small_stalled}"
    )
    return {
        "id": tw["id"],
        "family": tw["family"],
        "edit_desc": tw["edit_desc"],
        "vars": tw["vars"],
        "p_true": tw["p_true"],
        "p_false": tw["p_false"],
        "lean_certified": True,
        "auto_omega_grind_decide_stalled_both": tactic_stalled,
        "small_check_50_stalled": small_stalled,
        "stratum_hard_anti_shortcut": True,
    }


def main() -> None:
    t0 = time.perf_counter()
    out_dir = pathlib.Path("math_parallax")
    test_twins, stream_twins = build_splits()
    print(f"Certifying Math-PARALLAX v1.0: {len(test_twins)} test twins + {len(stream_twins)} disjoint stream twins = {2*(len(test_twins)+len(stream_twins))} Lean v4.37.1 propositions...", flush=True)

    with ThreadPoolExecutor(max_workers=10) as ex:
        test_ver = list(ex.map(audit_one, test_twins))
        stream_ver = list(ex.map(audit_one, stream_twins))

    dt = round(time.perf_counter() - t0, 2)
    test_meta = {
        "benchmark": "Math-PARALLAX v1.0 (Held-Out Test Split)",
        "lean_version": "4.37.1 (standalone zero-import)",
        "n_families": 8,
        "n_twins": len(test_ver),
        "n_propositions": 2 * len(test_ver),
        "all_lean_certified": True,
        "stratum_hard_anti_shortcut": len(test_ver),
        "build_sec": dt,
        "twins": test_ver,
    }
    stream_meta = {
        "benchmark": "Math-PARALLAX v1.0 (Disjoint Unlabeled Practice Stream)",
        "lean_version": "4.37.1 (standalone zero-import)",
        "n_families": 8,
        "n_twins": len(stream_ver),
        "n_propositions": 2 * len(stream_ver),
        "overlap_with_test": 0,
        "all_lean_certified": True,
        "stratum_hard_anti_shortcut": len(stream_ver),
        "twins": stream_ver,
    }
    (out_dir / "math_parallax_v1_0_test.json").write_text(json.dumps(test_meta, indent=2))
    (out_dir / "math_parallax_v1_0_stream.json").write_text(json.dumps(stream_meta, indent=2))
    fams = {}
    for r in test_ver:
        fams[r["family"]] = fams.get(r["family"], 0) + 1
    print(f"CERTIFIED 100/100 TEST TWINS + 40/40 STREAM TWINS (280 Lean props, 100% anti-shortcut HARD) in {dt}s!")
    for k, v in sorted(fams.items()):
        print(f"  {k:28s}: {v} test twins + 5 stream twins")


if __name__ == "__main__":
    main()
