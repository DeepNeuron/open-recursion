# Nano-Recursion v2: Continuous 2D Rocket Neural-MPC & Physical PARALLAX

## Plain-English Summary (What This Proves in 30 Seconds)

Up to now, our `nano-recursion` benchmarks lived on discrete grids (Mazes and Sudoku). Here we test whether the exact same tiny looped neural architecture transfers to **continuous physical control**: landing a 2D SpaceX-style rocket on a pad under reversing wind shear, engine throttle slew-rate limits, ground clearance, and real fuel flameout physics.

We trained both a **`2.50M` Looped Neural-MPC** (`44.15s` on an M5 Max laptop) and an **`8.51x` larger `21.29M` Flat Neural-MPC** (`89.0s`) **strictly on short, solvable landings** (`2.5s-4.0s`, `T in {10, 12, 14, 16}`, with **zero crashes or impossible low-fuel flights in training**). Then we tested them zero-shot on **unseen longer, high-wind descents** (`5.5s` OOD-Med `T=22` and `7.0s` OOD-Hard `T=28`) and on **Physical PARALLAX** (identical launch state and wind, differing only in whether fuel is just above vs. just below the exact physical survival minimum `F_min_box`):

- **`21.29M` Flat Neural-MPC:** Lands `95.0%` in-distribution, then crashes **`99.75%`** of the time on OOD-Med (`1/400 = 0.25%`) and **`99.25%`** on OOD-Hard (`3/400 = 0.75%`).
- **`2.50M` Dimensionally-Invariant Looped MPC (`8.51x` smaller):** Lands **`100.0%` (`400/400`)** on ID, **`99.0%` (`396/400`, `396x` Flat)** on unseen OOD-Med (with `0.005 m` mean horizontal pad error!), and **`94.0%` (`376/400`, `125.3x` Flat)** on unseen OOD-Hard (`89.75%` at `K=24`), while detecting **`100.0%` (`1.0000` AUROC)** of physically impossible low-fuel flights zero-shot.

<p align="center">
  <img src="rocket_landing_demo.gif" alt="Side-by-side real unseen T=28 flight: 21.29M Flat crashes, 2.50M Looped K=16 sticks a soft landing, and Physical PARALLAX twin fires zero-shot Abort" width="880"/>
</p>

<p align="center">
  <img src="rocket_mpc_chart.png" alt="3-panel chart: loop scaling vs 21.29M Flat, real T=28 trajectories bending onto the pad from K=1 to K=16, and Physical PARALLAX AUROC" width="900"/>
</p>

---

## How Dimensionally-Invariant Recursive Physics-Feedback Works

1. **Exact Ground-Truth Physics Oracle (`rocket_physics.py`):** Uses `scipy.optimize.linprog` (HiGHS) to solve the exact minimum-fuel powered-descent Linear Program subject to gravity (`g=1.0`), thruster bounds (`|ax|<=1.4`, `0<=ay<=2.6`), engine gimbal/throttle slew limits (`|d_ax|<=0.65`, `|d_ay|<=0.85`), ground clearance (`y_t >= 0`), and a soft touchdown box (`|x|<=0.60`, `|y|<=0.35`, `|vx|<=0.45`, `|vy|<=0.55`). Rollout verification enforces real fuel flameout whenever cumulative fuel exceeds `F_0`.
2. **Closed-Loop Iterative Refinement:** At each loop `k = 1..K`, our shared `2.50M` Looped Core takes its current burn plan `(ax^(k), ay^(k))`, runs exact vectorized 2D kinematics (`cumsum` in MLX), and reads the resulting terminal miss and fuel margin back into the next loop to output a damped control refinement `(d_ax, d_ay)`.
3. **Why Dimensional Invariance (`020c -> 020d`) Unlocked OOD Horizons:** In `020c`, feeding raw meter errors `x_T` caused classic Nyquist `T^2` loop-gain overshoot on unseen `T=22/28` (since position error scales with `T_sec^2`). Dividing terminal position error by `0.5 * T_sec^2` and velocity error by `T_sec` puts every feedback channel into **exact acceleration units (`m/s^2`)**, paired with normalized flight phase `t / (T - 1) in [0, 1]`, so the same learned loop works smoothly across unseen descent horizons.

---

## Full 4-Run Engineering & Diagnostic Denominator (Nothing Hidden)

All 4 sequential JSON runs are preserved in full:
1. **`pre_nano_020_rocket_results.json` (Fixed `T=16` Open-Loop):** `2.50M` Looped matched `21.29M` Flat (`99.8%` ID, `K=4: 23.8% -> K=8: 99.8%`), but both got `0.0%-0.5%` on `T=24/32` due to fixed-`T` training and out-of-range OOD magnitudes. Also self-caught an LP vs. verifier pad-tolerance mismatch on tight PARALLAX.
2. **`pre_nano_020b_rocket_ood_results.json` (Variable `T in {10,12,14,16}` Open-Loop):** `2.50M` Looped beat `21.29M` Flat on ID (`96.8%` vs `95.0%`) and hit `1.0000` / `0.9925` on exact box-matched Physical PARALLAX, but open-loop 1-shot control collapsed on `T=22/28` (`1.2%` / `0.5%`) because tiny acceleration errors double-integrate over longer horizons.
3. **`pre_nano_020c_recursive_rocket_results.json` (Recursive Physics-Feedback, Raw Meters):** Hit `100.0%` (`400/400`) ID and jumped `OOD-Med (T=22)` to `17.5%` at `K=2`, then oscillated down (`14.5% -> 2.8%`) due to Nyquist `T^2` loop-gain overshoot.
4. **`pre_nano_020d_dim_inv_rocket_results.json` (Dimensionally-Invariant `m/s^2` Physics-Feedback):** Eliminated `T^2` instability completely (`44.15s` training on M5 Max).

### Headline Results (`PRE-NANO-020d`, `n = 400` per split)

| Model | Params | ID (`T=16`) | Unseen OOD-Med (`T=22` + wind shear) | Unseen OOD-Hard (`T=28` + heavy wind) |
| :--- | :---: | :---: | :---: | :---: |
| **Flat Neural-MPC** (`2,400` steps) | `21.29M` | `380/400` (`95.0%`) | `1/400` (`0.25%`) | `3/400` (`0.75%`) |
| **Dim-Inv Looped MPC (`K=1`)** (`1,600` steps) | `2.50M` *(8.51x smaller)* | `95/400` (`23.75%`) | `99/400` (`24.75%`) | `59/400` (`14.75%`) |
| **Dim-Inv Looped MPC (`K=2`)** | `2.50M` | `329/400` (`82.25%`) | `350/400` (`87.50%`) | **`376/400` (`94.00%`, `125.3x` Flat)** |
| **Dim-Inv Looped MPC (`K=4`)** | `2.50M` | `399/400` (`99.75%`) | `394/400` (`98.50%`) | `372/400` (`93.00%`) |
| **Dim-Inv Looped MPC (`K=24`)** | `2.50M` | **`400/400` (`100.0%`)** | **`396/400` (`99.00%`, `396x` Flat)** | `359/400` (`89.75%`, `119.7x` Flat) |

### Exact Box-Matched Physical PARALLAX Zero-Shot Abort (`0` Impossible Flights in Train)

Identical initial state `(x0, y0, vx0, vy0)` and wind profile `w[0..T-1]`; only fuel differs: `1.12 * F_min_box` (LP-solvable) vs. `0.85 * F_min_box` (LP-proven `0.0%` feasible under exact verifier pad tolerances):

| Split (`n=400` pairs) | Solvable Land % | Impossible Land % | Pure Latent `dh_last` AUROC (Win) | Pure Control `du_last` AUROC (Win) | Rollout `terminal_miss` AUROC | Composite `abort_score` AUROC (Win) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **ID (`T=16`)** | `74.75%` | `0.0%` | `0.7487` (`83.0%`) | `0.7153` (`78.8%`) | `0.9999` | **`1.0000` (`100.0%`)** |
| **OOD-Med (`T=22`)** | `98.25%` | `0.0%` | `0.5327` (`56.5%`) | `0.5259` (`51.8%`) | `1.0000` | **`1.0000` (`100.0%`)** |
| **OOD-Hard (`T=28`)** | `88.75%` | `0.0%` | `0.6029` (`64.8%`) | `0.5371` (`55.3%`) | `1.0000` | **`1.0000` (`100.0%`)** |

---

## Honest Caveats & Gate Accounting
- **Gate 1 (OOD landing win):** PASSED (`+98.75 pp` Med / `+93.25 pp` Hard).
- **Gate 2 (Strict monotonicity `K=1..16`):** MISSED strictly (`OOD-Med` dipped `-0.5 pp` at `K=8` before reaching `99.0%` at `K=24`; `OOD-Hard` peaked at `94.0%` at `K=2` and settled stably at `88.25%-89.75%` through `K=24`), so the full 3-gate bundle is recorded honestly as `inconclusive`.
- **Gate 3 (Physical PARALLAX):** Composite `abort_score` achieves `1.0000` AUROC across all 3 splits, driven primarily by closed-loop rollout `terminal_miss` + `fuel_excess`, whereas pure internal latent step norm `dh_last` alone scores `0.7487` on ID (`83.0%` win) and `0.533-0.603` on OOD.
- **Physics-in-the-loop scope:** Unlike the 2D Maze and Sudoku models (no simulator inside the loop), `PRE-NANO-020d` embeds exact differentiable 2D rocket kinematics inside each loop iteration. A multi-pass re-fed Flat baseline remains an open follow-up control.

---

## Files in This Directory & 1-Command Offline Verification

| File | Purpose |
| :--- | :--- |
| `verify_rocket_artifacts.py` | Offline Python 3 + NumPy/SciPy verifier (audits all 4 JSON runs + runs 10 live HiGHS LP & flameout checks) |
| `rocket_physics.py` | Exact 2D rocket kinematics, HiGHS minimum-fuel LP oracle, and fuel-flameout rollout verifier |
| `run_pre_nano_020d_dim_inv_rocket.py` | Full MLX training, evaluation, and Physical PARALLAX script for `PRE-NANO-020d` |
| `pre_nano_020*_results.json` (4 files) | Complete 4-run sequential denominator (`020`, `020b`, `020c`, `020d`) |
| `rocket_mpc_chart.png` | 3-panel summary figure (loop scaling, real `T=28` paths, Physical PARALLAX AUROC) |
| `rocket_landing_demo.gif` | Animated side-by-side real unseen `T=28` flight (`21.29M` Flat crash vs. `2.50M` Looped soft landing vs. PARALLAX Abort) |

```sh
# Verify all 4 JSON runs + 10 live HiGHS LP & flameout physics checks (zero MLX needed)
cd research/nano-recursion/v2-rocket-mpc
python3 verify_rocket_artifacts.py
```

Companion lab repo: https://github.com/rbethencourt/nano-recursion
