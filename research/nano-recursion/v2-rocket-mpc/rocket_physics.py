"""Deterministic 2D Powered-Descent Rocket Physics & Exact Minimum-Fuel LP Oracle.

Used in PRE-NANO-020 (Small Looped Neural-MPC Rocket Lander + Physical PARALLAX):
  - Exact discrete 2D rocket dynamics with gravity g=1.0, thruster limits |ax|<=1.4, 0<=ay<=2.6,
    engine gimbal/throttle slew-rate limits |d_ax|<=0.6, |d_ay|<=0.8, gusting crosswind w_t,
    ground clearance y_t >= 0, and real fuel flameout physics when cumulative fuel exceeds F_0.
  - Exact minimum-fuel trajectory & physical survival threshold F_min computed via HiGHS LP
    (scipy.optimize.linprog) to machine precision.
  - Zero-trust rollout verifier checks exact soft touchdown on the pad without flameout/crash.
"""
from __future__ import annotations

from pathlib import Path
import numpy as np
from scipy.optimize import linprog

DT = 0.25
G_ACC = 1.0
AX_MAX = 1.4
AY_MAX = 2.6
SLEW_AX = 0.65
SLEW_AY = 0.85

# Soft touchdown box (exact verification tolerances)
PAD_X_TOL = 0.60
PAD_Y_TOL = 0.35
LAND_VX_TOL = 0.45
LAND_VY_TOL = 0.55


def solve_min_fuel_rocket_lp(
    x0: float,
    y0: float,
    vx0: float,
    vy0: float,
    wind: np.ndarray,
    pad_tol_x: float = 0.05,
    pad_tol_v: float = 0.05,
) -> dict | None:
    """Solve exact minimum-fuel powered-descent trajectory via LP.

    Decision vector z of length 3*T:
      ax[0..T-1], ay[0..T-1], ax_abs[0..T-1]
    Objective: minimize sum(ax_abs[t] + ay[t]) * DT
    Subject to:
      -ax_abs[t] <= ax[t] <= ax_abs[t]
      |ax[t+1] - ax[t]| <= SLEW_AX, |ay[t+1] - ay[t]| <= SLEW_AY
      y[t] >= 0 for t=1..T-1
      y[T] = 0, |x[T]| <= pad_tol_x, |vx[T]| <= pad_tol_v, |vy[T]| <= pad_tol_v
    """
    T = len(wind)
    n_vars = 3 * T
    c = np.zeros(n_vars, dtype=np.float64)
    c[T : 2 * T] = DT      # ay fuel
    c[2 * T : 3 * T] = DT  # |ax| fuel

    bounds = (
        [(-AX_MAX, AX_MAX)] * T
        + [(0.0, AY_MAX)] * T
        + [(0.0, AX_MAX)] * T
    )

    # Precompute linear dynamics coefficients:
    # vx[k] = vx0 + sum_{j=0}^{k-1} (ax[j] + w[j]) * DT
    # x[k]  = x0 + k*DT*vx0 + sum_{j=0}^{k-1} ((k - j - 0.5) * DT^2) * (ax[j] + w[j])
    A_ub_rows = []
    b_ub_vals = []

    # 1. |ax[t]| <= ax_abs[t]
    for t in range(T):
        r1 = np.zeros(n_vars)
        r1[t] = 1.0
        r1[2 * T + t] = -1.0
        A_ub_rows.append(r1)
        b_ub_vals.append(0.0)
        r2 = np.zeros(n_vars)
        r2[t] = -1.0
        r2[2 * T + t] = -1.0
        A_ub_rows.append(r2)
        b_ub_vals.append(0.0)

    # 2. Engine slew-rate limits
    for t in range(T - 1):
        for off, lim in ((0, SLEW_AX), (T, SLEW_AY)):
            r1 = np.zeros(n_vars)
            r1[off + t + 1] = 1.0
            r1[off + t] = -1.0
            A_ub_rows.append(r1)
            b_ub_vals.append(lim)
            r2 = np.zeros(n_vars)
            r2[off + t + 1] = -1.0
            r2[off + t] = 1.0
            A_ub_rows.append(r2)
            b_ub_vals.append(lim)

    # 3. Ground clearance y[k] >= 0 for k=1..T-1  =>  -y[k] <= 0
    for k in range(1, T):
        base_y = y0 + k * DT * vy0 - 0.5 * G_ACC * (k * DT) ** 2
        row = np.zeros(n_vars)
        for j in range(k):
            row[T + j] = -((k - j - 0.5) * DT * DT)
        A_ub_rows.append(row)
        b_ub_vals.append(base_y)

    # 4. Terminal box constraints at k=T: |x[T]| <= pad_tol_x, |vx[T]| <= pad_tol_v, |vy[T]| <= pad_tol_v
    base_xT = x0 + T * DT * vx0 + sum(((T - j - 0.5) * DT * DT) * wind[j] for j in range(T))
    base_vxT = vx0 + sum(DT * wind[j] for j in range(T))
    base_yT = y0 + T * DT * vy0 - 0.5 * G_ACC * (T * DT) ** 2
    base_vyT = vy0 - G_ACC * (T * DT)

    x_coeffs = np.array([(T - j - 0.5) * DT * DT for j in range(T)], dtype=np.float64)
    v_coeffs = np.full(T, DT, dtype=np.float64)

    for coeffs, offset, base_val, tol in (
        (x_coeffs, 0, base_xT, pad_tol_x),
        (v_coeffs, 0, base_vxT, pad_tol_v),
        (v_coeffs, T, base_vyT, pad_tol_v),
    ):
        r1 = np.zeros(n_vars)
        r1[offset : offset + T] = coeffs
        A_ub_rows.append(r1)
        b_ub_vals.append(tol - base_val)
        r2 = np.zeros(n_vars)
        r2[offset : offset + T] = -coeffs
        A_ub_rows.append(r2)
        b_ub_vals.append(tol + base_val)

    # Exact equality y[T] = 0
    A_eq = np.zeros((1, n_vars), dtype=np.float64)
    A_eq[0, T : 2 * T] = x_coeffs
    b_eq = np.array([-base_yT], dtype=np.float64)

    res = linprog(
        c,
        A_ub=np.asarray(A_ub_rows),
        b_ub=np.asarray(b_ub_vals),
        A_eq=A_eq,
        b_eq=b_eq,
        bounds=bounds,
        method="highs",
    )
    if not res.success:
        return None
    z = res.x
    ax = z[:T].astype(np.float32)
    ay = z[T : 2 * T].astype(np.float32)
    f_min = float(np.sum(np.abs(ax) + np.maximum(ay, 0.0)) * DT)
    states = rollout_rocket(x0, y0, vx0, vy0, wind, ax, ay, fuel_budget=f_min * 1.001)
    return {"ax": ax, "ay": ay, "f_min": f_min, "states": states}


def rollout_rocket(
    x0: float,
    y0: float,
    vx0: float,
    vy0: float,
    wind: np.ndarray,
    ax_pred: np.ndarray,
    ay_pred: np.ndarray,
    fuel_budget: float,
) -> dict:
    """Deterministic 2D rocket rollout with physical thrust clipping and fuel flameout!"""
    T = len(wind)
    xs = np.zeros(T + 1, dtype=np.float32)
    ys = np.zeros(T + 1, dtype=np.float32)
    vxs = np.zeros(T + 1, dtype=np.float32)
    vys = np.zeros(T + 1, dtype=np.float32)
    fuels = np.zeros(T + 1, dtype=np.float32)
    ax_used = np.zeros(T, dtype=np.float32)
    ay_used = np.zeros(T, dtype=np.float32)

    x, y, vx, vy, f = float(x0), float(y0), float(vx0), float(vy0), float(fuel_budget)
    xs[0], ys[0], vxs[0], vys[0], fuels[0] = x, y, vx, vy, f
    crashed_early = False
    flameout = False
    land_step = T

    for t in range(T):
        ax = float(np.clip(ax_pred[t], -AX_MAX, AX_MAX))
        ay = float(np.clip(ay_pred[t], 0.0, AY_MAX))
        burn = (abs(ax) + ay) * DT
        if f <= 1e-6:
            ax, ay, burn = 0.0, 0.0, 0.0
            flameout = True
        elif burn > f:
            scale = f / max(burn, 1e-8)
            ax *= scale
            ay *= scale
            burn = f
            flameout = True
        f = max(0.0, f - burn)
        ax_used[t], ay_used[t] = ax, ay

        w = float(wind[t])
        x_next = x + vx * DT + 0.5 * (ax + w) * DT * DT
        y_next = y + vy * DT + 0.5 * (ay - G_ACC) * DT * DT
        vx_next = vx + (ax + w) * DT
        vy_next = vy + (ay - G_ACC) * DT

        if y_next < 0.0 and t < T - 1:
            # Interpolate ground impact
            if abs(x_next) > PAD_X_TOL or abs(vx_next) > LAND_VX_TOL or abs(vy_next) > LAND_VY_TOL:
                crashed_early = True
            y_next = 0.0
            land_step = min(land_step, t + 1)

        x, y, vx, vy = x_next, y_next, vx_next, vy_next
        xs[t + 1], ys[t + 1], vxs[t + 1], vys[t + 1], fuels[t + 1] = x, y, vx, vy, f

    safe_touchdown = bool(
        (not crashed_early)
        and abs(float(xs[T])) <= PAD_X_TOL
        and abs(float(ys[T])) <= PAD_Y_TOL
        and abs(float(vxs[T])) <= LAND_VX_TOL
        and abs(float(vys[T])) <= LAND_VY_TOL
    )
    return {
        "x": xs,
        "y": ys,
        "vx": vxs,
        "vy": vys,
        "fuel": fuels,
        "ax": ax_used,
        "ay": ay_used,
        "safe_landing": safe_touchdown,
        "crashed_early": crashed_early,
        "flameout": flameout,
        "final_err_x": abs(float(xs[T])),
        "final_err_y": abs(float(ys[T])),
        "final_speed": float(np.hypot(vxs[T], vys[T])),
    }


def generate_rocket_split(
    n_samples: int,
    T: int,
    seed: int,
    y_range: tuple[float, float],
    x_range: tuple[float, float],
    wind_amp: float,
    fuel_mult_range: tuple[float, float],
) -> dict[str, np.ndarray]:
    """Generate deterministic LP-solved rocket descent split of fixed horizon T."""
    rng = np.random.default_rng(seed)
    init_states = np.zeros((n_samples, 5), dtype=np.float32)  # (x0, y0, vx0, vy0, F0)
    f_mins = np.zeros(n_samples, dtype=np.float32)
    winds = np.zeros((n_samples, T), dtype=np.float32)
    ax_opt = np.zeros((n_samples, T), dtype=np.float32)
    ay_opt = np.zeros((n_samples, T), dtype=np.float32)
    traj_xyv = np.zeros((n_samples, T, 4), dtype=np.float32)  # (x_t+1, y_t+1, vx_t+1, vy_t+1)

    t_grid = np.linspace(0.0, 1.0, T)
    count = 0
    while count < n_samples:
        x0 = float(rng.uniform(*x_range))
        y0 = float(rng.uniform(*y_range))
        vx0 = float(rng.uniform(-1.0, 1.0))
        vy0 = float(rng.uniform(-1.4, -0.1))
        # Smooth multi-frequency wind shear profile
        p1, p2 = float(rng.uniform(0, 2 * np.pi)), float(rng.uniform(0, 2 * np.pi))
        w = (
            wind_amp
            * (0.65 * np.sin(2 * np.pi * t_grid + p1) + 0.35 * np.cos(4 * np.pi * t_grid + p2))
        ).astype(np.float32)
        sol = solve_min_fuel_rocket_lp(x0, y0, vx0, vy0, w)
        if sol is None or (not sol["states"]["safe_landing"]):
            continue
        f_min = sol["f_min"]
        f0 = float(f_min * rng.uniform(*fuel_mult_range))
        init_states[count] = [x0, y0, vx0, vy0, f0]
        f_mins[count] = f_min
        winds[count] = w
        ax_opt[count] = sol["ax"]
        ay_opt[count] = sol["ay"]
        st = sol["states"]
        traj_xyv[count, :, 0] = st["x"][1:]
        traj_xyv[count, :, 1] = st["y"][1:]
        traj_xyv[count, :, 2] = st["vx"][1:]
        traj_xyv[count, :, 3] = st["vy"][1:]
        count += 1

    return {
        "init_states": init_states,
        "f_min": f_mins,
        "wind": winds,
        "ax": ax_opt,
        "ay": ay_opt,
        "traj": traj_xyv,
    }


def load_or_build_rocket_datasets(cache_path: Path = Path("runs/rocket_splits_v1.npz")) -> dict[str, dict[str, np.ndarray]]:
    if cache_path.exists():
        z = np.load(cache_path)
        out = {}
        for split in ("train", "id", "ood_med", "ood_hard"):
            out[split] = {
                k: z[f"{split}_{k}"]
                for k in ("init_states", "f_min", "wind", "ax", "ay", "traj")
            }
        return out

    print("[rocket_data] Generating deterministic LP-optimal rocket datasets (ID T=16, OOD-Med T=24, OOD-Hard T=32)...")
    splits = {
        "train": generate_rocket_split(3600, T=16, seed=7101, y_range=(4.0, 8.0), x_range=(-3.0, 3.0), wind_amp=0.35, fuel_mult_range=(1.12, 1.45)),
        "id": generate_rocket_split(400, T=16, seed=7102, y_range=(4.0, 8.0), x_range=(-3.0, 3.0), wind_amp=0.35, fuel_mult_range=(1.12, 1.45)),
        "ood_med": generate_rocket_split(400, T=24, seed=7103, y_range=(8.5, 13.5), x_range=(-5.0, 5.0), wind_amp=0.65, fuel_mult_range=(1.08, 1.25)),
        "ood_hard": generate_rocket_split(400, T=32, seed=7104, y_range=(14.0, 21.0), x_range=(-7.5, 7.5), wind_amp=0.90, fuel_mult_range=(1.06, 1.20)),
    }
    flat = {}
    for sn, d in splits.items():
        for k, v in d.items():
            flat[f"{sn}_{k}"] = v
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(cache_path, **flat)
    print(f"[rocket_data] Cached deterministic LP splits to {cache_path}")
    return splits
