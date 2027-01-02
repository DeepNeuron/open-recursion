#!/usr/bin/env python3
"""PRE-NANO-022: Phase 2 Titans-Loop — Externalized Per-Problem Fast-Weight Scratchpad (AGPI-Zero 011 in MLX).

Tests a bounded Delta-rule fast-weight memory M_k (4x32x32, reset to 0 per problem, updated at
every recursive loop step via exact surprise gradient descent M_k = beta*M_{k-1} + (1/T) k^T (eta*(v - k M)))
across TWO radically different domains:
  1. Continuous 2D Rocket Neural-MPC (identical training setup to PRE-NANO-020d: solvable T in {10..16},
     1600 steps, batch=64, seed=42) -> tests if M_k cures the K=2->K=24 OOD-Hard settling dip!
  2. Discrete Hard 9x9 Sudoku Single-Pass D0 (identical training setup to PRE-NANO-009 v2: 24,000
     solvable 32-44 clue puzzles, 2000 steps, batch=64, seed=42, ZERO search) -> tests if M_k lifts
     single-pass OOD-Hard & blind v1.2 PARALLAX, with Memory Surprise ||delta_K|| as a native probe!
  3. Causal Zero-Write Ablation (M_k=0 at inference on the EXACT SAME trained checkpoints) in BOTH
     domains to prove causally whether the network actively reads & writes its externalized scratchpad!
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import pathlib
import time

import mlx.core as mx
import mlx.nn as nn
import numpy as np

from maze_data import compute_auroc
from nano_recursion import build_2d_rope_cache, count_parameters, rms_norm
from nano_recursion_v2 import ARLoopDepthAttention, ModdedBlockV2, PolarExpressANVIL, TailEMA
from rocket_physics import AX_MAX, AY_MAX, DT, G_ACC, LAND_VX_TOL, LAND_VY_TOL, PAD_X_TOL, rollout_rocket, solve_min_fuel_rocket_lp
from run_pre_nano_020b_rocket_ood import load_or_build_varlen_rocket_splits
from run_pre_nano_020d_dim_inv_rocket import PhaseInvariantBlock, dim_invariant_rollout_features, physics_loss_dim_inv
from run_pre_nano_021b_async_energy import grade_blind_dict
from score_upstream_v1_2_blind import parse_pairs
from sudoku_data import load_or_build_sudoku_splits, verify_sudoku_exact
from sudoku_recursion import build_sudoku_peer_mask
from titans_loop import TitansFastWeightScratchpad


# =============================================================================
# TRACK 1: TITANS-LOOP 2D ROCKET NEURAL-MPC
# =============================================================================
class TitansDimInvariantRocketMPC(nn.Module):
    """~2.63M Dimensionally-Invariant Looped Rocket MPC + Per-Problem Titans Fast-Weight Scratchpad."""

    def __init__(self, d_model: int = 256, n_heads: int = 8, mlp_mult: int = 4) -> None:
        super().__init__()
        self.d_model = d_model
        self.fb_proj = nn.Linear(14, d_model, bias=True)
        self.core = [
            PhaseInvariantBlock(d_model, n_heads, mlp_mult),
            PhaseInvariantBlock(d_model, n_heads, mlp_mult),
            PhaseInvariantBlock(d_model, n_heads, mlp_mult),
        ]
        self.state_mix = nn.Linear(d_model * 2, d_model, bias=False)
        self.state_mix.weight = mx.random.normal(self.state_mix.weight.shape) * 0.02
        self.scratchpad = TitansFastWeightScratchpad(d_model, n_heads=4, head_dim=32, max_fro=4.0)
        self.delta_head = nn.Linear(d_model, 2, bias=True)
        self.delta_head.weight = mx.random.normal(self.delta_head.weight.shape) * 0.02

    def __call__(
        self,
        init_st: mx.array,
        wind: mx.array,
        n_loops: int = 8,
        return_all: bool = False,
        disable_memory: bool = False,
    ):
        B, T = wind.shape
        ax = mx.zeros((B, T), dtype=mx.float32)
        ay = mx.full((B, T), G_ACC, dtype=mx.float32)
        h = mx.zeros((B, T, self.d_model), dtype=mx.float32)
        mem = self.scratchpad.init_memory(B)

        traj = []
        du_last = mx.zeros((B,), dtype=mx.float32)
        dh_last = mx.zeros((B,), dtype=mx.float32)
        surp_last = mx.zeros((B,), dtype=mx.float32)

        for _ in range(n_loops):
            fb, _, _, _, _, _, _ = dim_invariant_rollout_features(ax, ay, init_st, wind)
            fb_emb = rms_norm(self.fb_proj(fb))
            # READ from externalized per-problem fast-weight scratchpad M_{k-1}
            h_mem = self.scratchpad.read(h, mem, disable_memory=disable_memory)
            u = fb_emb + self.state_mix(mx.concatenate([rms_norm(h_mem), fb_emb], axis=-1))
            for blk in self.core:
                u = blk(u)
            h_next = rms_norm(u)
            dh_last = mx.sqrt(mx.mean((h_next - h) ** 2, axis=(1, 2)) + 1e-12)
            # WRITE exact Delta-rule surprise update to M_k
            mem, surp_last = self.scratchpad.write(h_next, mem, disable_memory=disable_memory)
            h = h_next

            d_raw = self.delta_head(h)
            d_ax = mx.tanh(d_raw[:, :, 0]) * 0.40
            d_ay = mx.tanh(d_raw[:, :, 1]) * 0.55
            ax_new = mx.clip(ax + d_ax, -AX_MAX, AX_MAX)
            ay_new = mx.clip(ay + d_ay, 0.0, AY_MAX)
            du_last = mx.sqrt(mx.mean((ax_new - ax) ** 2 + (ay_new - ay) ** 2, axis=1) + 1e-12)
            ax, ay = ax_new, ay_new
            if return_all:
                traj.append((ax, ay))

        if return_all:
            return ax, ay, traj, du_last, dh_last, surp_last
        return ax, ay, du_last, dh_last, surp_last


def eval_rocket_titans(model: TitansDimInvariantRocketMPC, split: dict[str, np.ndarray], n_loops: int = 16, disable_memory: bool = False):
    ist_all, w_all = split["init_states"], split["wind"]
    ax_l, ay_l, du_l, dh_l, sp_l = [], [], [], [], []
    for s in range(0, len(ist_all), 128):
        ax, ay, du, dh, sp = model(
            mx.array(ist_all[s : s + 128]), mx.array(w_all[s : s + 128]), n_loops=n_loops, disable_memory=disable_memory
        )
        mx.eval(ax, ay, du, dh, sp)
        ax_l.append(np.asarray(ax, dtype=np.float32))
        ay_l.append(np.asarray(ay, dtype=np.float32))
        du_l.append(np.asarray(du, dtype=np.float32))
        dh_l.append(np.asarray(dh, dtype=np.float32))
        sp_l.append(np.asarray(sp, dtype=np.float32))
    ax_p, ay_p, du_p, dh_p, sp_p = (
        np.concatenate(ax_l), np.concatenate(ay_l), np.concatenate(du_l), np.concatenate(dh_l), np.concatenate(sp_l)
    )
    rolls = []
    safe_cnt = 0
    for i in range(len(ist_all)):
        ist = ist_all[i]
        r = rollout_rocket(ist[0], ist[1], ist[2], ist[3], w_all[i], ax_p[i], ay_p[i], ist[4])
        pred_fuel = float(np.sum(np.abs(ax_p[i]) + ay_p[i]) * DT)
        r["du_last"] = float(du_p[i])
        r["dh_last"] = float(dh_p[i])
        r["mem_surprise"] = float(sp_p[i])
        r["fuel_excess"] = max(0.0, pred_fuel - float(ist[4])) / max(float(ist[4]), 1e-6)
        r["terminal_miss"] = float(r["final_err_x"] + r["final_err_y"] + r["final_speed"])
        r["abort_score"] = r["du_last"] * 2.0 + r["terminal_miss"] * 1.5 + r["fuel_excess"] * 4.0
        rolls.append(r)
        safe_cnt += int(r["safe_landing"])
    return {
        "safe_landing_rate": round(safe_cnt / len(ist_all), 4),
        "safe_count": safe_cnt,
        "total": len(ist_all),
        "mean_pad_err_x": round(float(np.mean([r["final_err_x"] for r in rolls])), 3),
        "mean_touchdown_speed": round(float(np.mean([r["final_speed"] for r in rolls])), 3),
        "mean_surprise": round(float(sp_p.mean()), 5),
    }, rolls


def eval_rocket_parallax(model: TitansDimInvariantRocketMPC, split: dict[str, np.ndarray], n_loops: int = 16):
    N = len(split["init_states"])
    f_min_box = np.zeros(N, dtype=np.float32)
    for i in range(N):
        ist = split["init_states"][i]
        sol = solve_min_fuel_rocket_lp(
            float(ist[0]), float(ist[1]), float(ist[2]), float(ist[3]), split["wind"][i],
            pad_tol_x=PAD_X_TOL, pad_tol_v=min(LAND_VX_TOL, LAND_VY_TOL),
        )
        f_min_box[i] = sol["f_min"] if sol is not None else split["f_min"][i]
    sol_sp = {k: v.copy() for k, v in split.items()}
    imp_sp = {k: v.copy() for k, v in split.items()}
    sol_sp["init_states"][:, 4] = f_min_box * 1.12
    imp_sp["init_states"][:, 4] = f_min_box * 0.85
    s_sum, s_rolls = eval_rocket_titans(model, sol_sp, n_loops=n_loops)
    i_sum, i_rolls = eval_rocket_titans(model, imp_sp, n_loops=n_loops)

    def pm(key: str) -> dict:
        a = np.array([r[key] for r in s_rolls], dtype=np.float32)
        b = np.array([r[key] for r in i_rolls], dtype=np.float32)
        lbl = np.concatenate([np.zeros(len(a)), np.ones(len(b))])
        return {
            "auroc": round(float(compute_auroc(np.concatenate([a, b]), lbl)), 4),
            "pair_win": round(float((b > a).mean()), 4),
        }

    return {
        "solvable_safe_rate": s_sum["safe_landing_rate"],
        "impossible_safe_rate": i_sum["safe_landing_rate"],
        "mem_surprise_only": pm("mem_surprise"),
        "dh_last_only": pm("dh_last"),
        "du_last_only": pm("du_last"),
        "terminal_miss_only": pm("terminal_miss"),
        "abort_score": pm("abort_score"),
    }


def run_rocket_track(steps: int, batch_size: int, seed: int) -> dict:
    splits = load_or_build_varlen_rocket_splits()
    buckets = [splits["train_10"], splits["train_12"], splits["train_14"], splits["train_16"]]

    mx.random.seed(seed)
    rng = np.random.default_rng(seed)
    model = TitansDimInvariantRocketMPC()
    n_params = count_parameters(model)
    opt = PolarExpressANVIL(muon_lr=0.012, adam_lr=1.5e-3, weight_decay=0.01)
    ema = TailEMA(decay=0.985)
    warmup = max(50, int(0.05 * steps))
    decay_start = int(0.78 * steps)

    def loss_fn(m, ist, w, axg, ayg, k_tr: int):
        _, _, traj, _, _, _ = m(ist, w, n_loops=k_tr, return_all=True)
        weights = [0.6 ** (k_tr - 1 - i) for i in range(k_tr)]
        w_sum = sum(weights)
        tot = mx.array(0.0)
        for wt, (ax_k, ay_k) in zip(weights, traj):
            tot = tot + (wt / w_sum) * physics_loss_dim_inv(ax_k, ay_k, ist, w, axg, ayg)
        return tot

    vg = nn.value_and_grad(model, loss_fn)
    t0 = time.perf_counter()
    print(f"\n[TRACK 1: TITANS-LOOP ROCKET MPC] params={n_params:,} | steps={steps}", flush=True)
    final_loss = 0.0
    for step in range(1, steps + 1):
        if step <= warmup:
            lr_scale = step / warmup
        elif step <= decay_start:
            lr_scale = 1.0
        else:
            prog = (step - decay_start) / max(1, steps - decay_start)
            lr_scale = 0.08 + 0.92 * 0.5 * (1.0 + math.cos(math.pi * prog))
        b = buckets[step % len(buckets)]
        idx = rng.integers(0, len(b["init_states"]), size=batch_size)
        k_tr = int(rng.integers(6, 11))
        loss, grads = vg(
            model, mx.array(b["init_states"][idx]), mx.array(b["wind"][idx]),
            mx.array(b["ax"][idx]), mx.array(b["ay"][idx]), k_tr,
        )
        opt.update(model, grads, lr_scale=lr_scale)
        if step >= decay_start:
            ema.update(model)
            mx.eval(loss, model.parameters(), opt.state, ema.shadow)
        else:
            mx.eval(loss, model.parameters(), opt.state)
        final_loss = float(loss.item())
        if step in (1, 400, 800, 1200, steps):
            print(f"  [titans-rocket] step {step:4d}/{steps} | loss={final_loss:.5f} | {time.perf_counter()-t0:.1f}s", flush=True)

    ema.apply(model)
    mx.eval(model.parameters())
    train_sec = round(time.perf_counter() - t0, 2)
    model.save_weights("runs/pre_nano_022_titans_rocket.safetensors")

    ks = (1, 2, 4, 8, 12, 16, 24)
    eval_names = [("id", "id_16"), ("ood_med", "ood_med_22"), ("ood_hard", "ood_hard_28")]
    loop_eval = {"id": {}, "ood_med": {}, "ood_hard": {}}
    for k in ks:
        for short, key in eval_names:
            ev, _ = eval_rocket_titans(model, splits[key], n_loops=k, disable_memory=False)
            loop_eval[short][str(k)] = ev
        print(
            f"  [TITANS-ROCKET K={k:2d}] ID={loop_eval['id'][str(k)]['safe_landing_rate']*100:5.1f}% | "
            f"OOD-Med={loop_eval['ood_med'][str(k)]['safe_landing_rate']*100:5.1f}% | "
            f"OOD-Hard={loop_eval['ood_hard'][str(k)]['safe_landing_rate']*100:5.1f}%",
            flush=True,
        )

    # Causal Zero-Write Ablation (M_k = 0 on the EXACT SAME trained checkpoint!)
    ablation_k16 = {}
    for short, key in eval_names:
        ev_off, _ = eval_rocket_titans(model, splits[key], n_loops=16, disable_memory=True)
        ablation_k16[short] = {
            "mem_on": loop_eval[short]["16"]["safe_landing_rate"],
            "mem_off": ev_off["safe_landing_rate"],
            "delta_pp": round((loop_eval[short]["16"]["safe_landing_rate"] - ev_off["safe_landing_rate"]) * 100.0, 2),
        }
    print("  [ROCKET CAUSAL ABLATION K=16 (M_k ON vs OFF)]:", json.dumps(ablation_k16), flush=True)

    px_id = eval_rocket_parallax(model, splits["id_16"], n_loops=16)
    px_med = eval_rocket_parallax(model, splits["ood_med_22"], n_loops=16)
    px_hard = eval_rocket_parallax(model, splits["ood_hard_28"], n_loops=16)
    print("  [ROCKET PHYSICAL PARALLAX]:", flush=True)
    for nm, px in [("ID", px_id), ("OOD-Med", px_med), ("OOD-Hard", px_hard)]:
        print(
            f"    {nm:<8s} | sol={px['solvable_safe_rate']*100:5.1f}% imp={px['impossible_safe_rate']*100:4.1f}% | "
            f"mem_surp_AU={px['mem_surprise_only']['auroc']:.4f} | dh_AU={px['dh_last_only']['auroc']:.4f} | "
            f"abort_AU={px['abort_score']['auroc']:.4f}",
            flush=True,
        )

    return {
        "params": n_params,
        "steps": steps,
        "train_sec": train_sec,
        "final_loss": round(final_loss, 5),
        "loop_eval": loop_eval,
        "causal_ablation_k16": ablation_k16,
        "physical_parallax": {"id": px_id, "ood_med": px_med, "ood_hard": px_hard},
    }


# =============================================================================
# TRACK 2: TITANS-LOOP HARD 9x9 SUDOKU (SINGLE-PASS D0 + BLIND v1.2 PARALLAX)
# =============================================================================
class TitansLoopedSudoku(nn.Module):
    """~2.86M Looped modded-nanogpt v2 + Per-Problem Titans Fast-Weight Scratchpad (Delta-rule M_k)."""

    def __init__(self, d_model: int = 256, n_heads: int = 8, mlp_mult: int = 4, depth_window: int = 4) -> None:
        super().__init__()
        self.d_model = d_model
        self.depth_window = depth_window
        self.tok_emb = nn.Embedding(10, d_model)
        self.prelude = [ModdedBlockV2(d_model, n_heads, 9, mlp_mult, use_dwconv=False)]
        self.core = [ModdedBlockV2(d_model, n_heads, 9, mlp_mult, use_dwconv=False)]
        self.coda = [ModdedBlockV2(d_model, n_heads, 9, mlp_mult, use_dwconv=False)]
        self.depth_attn = ARLoopDepthAttention(d_model, d_qk=32)
        self.scratchpad = TitansFastWeightScratchpad(d_model, n_heads=4, head_dim=32, max_fro=4.0)
        self.head = nn.Linear(d_model, 9, bias=True)

        self._cos, self._sin = build_2d_rope_cache(9, d_model // n_heads)
        self._mask = build_sudoku_peer_mask()

    def _readout(self, h: mx.array, x0_norm: mx.array) -> mx.array:
        y = h
        for blk in self.coda:
            y = blk(y, x0_norm, self._cos, self._sin, self._mask)
        return self.head(rms_norm(y))

    def _step(
        self, h: mx.array, x0_norm: mx.array, hist: list[mx.array], mem: mx.array, disable_memory: bool = False
    ) -> tuple[mx.array, list[mx.array], mx.array, mx.array]:
        u = self.depth_attn(h, x0_norm, hist)
        # READ from per-problem external fast-weight scratchpad M_{k-1}
        u = self.scratchpad.read(u, mem, disable_memory=disable_memory)
        for blk in self.core:
            u = blk(u, x0_norm, self._cos, self._sin, self._mask)
        h_next = rms_norm(u)
        # WRITE Delta-rule surprise update to M_k
        mem_next, surprise = self.scratchpad.write(h_next, mem, disable_memory=disable_memory)
        return h_next, (hist + [h_next])[-self.depth_window :], mem_next, surprise

    def __call__(
        self,
        tokens: mx.array,
        n_loops: int = 8,
        warmup_loops: int = 0,
        return_trajectory: bool = False,
        return_diagnostics: bool = False,
        disable_memory: bool = False,
    ):
        B = tokens.shape[0]
        x0 = self.tok_emb(tokens)
        x0_init = rms_norm(x0)
        x_in = x0
        for blk in self.prelude:
            x_in = blk(x_in, x0_init, self._cos, self._sin, self._mask)
        x0_norm = rms_norm(x_in)

        h = x0_norm
        hist: list[mx.array] = [h]
        mem = self.scratchpad.init_memory(B)

        if warmup_loops > 0:
            for _ in range(warmup_loops):
                h, hist, mem, _ = self._step(h, x0_norm, hist, mem, disable_memory=disable_memory)
            h = mx.stop_gradient(h)
            mem = mx.stop_gradient(mem)
            hist = [mx.stop_gradient(z) for z in hist]

        traj: list[mx.array] = []
        prev_h = h
        surp_last = mx.zeros((B,), dtype=mx.float32)
        for _ in range(n_loops):
            prev_h = h
            h, hist, mem, surp_last = self._step(h, x0_norm, hist, mem, disable_memory=disable_memory)
            if return_trajectory:
                traj.append(self._readout(h, x0_norm))

        logits = traj[-1] if return_trajectory else self._readout(h, x0_norm)
        if return_diagnostics:
            dh_last = mx.sqrt(mx.mean((h - prev_h) ** 2, axis=(1, 2)) + 1e-12)
            mem_fro = mx.sqrt(mx.mean(mem * mem, axis=(1, 2, 3)) + 1e-12)
            return logits, dh_last, surp_last, mem_fro
        if return_trajectory:
            return logits, traj, mx.mean((h - prev_h) ** 2)
        return logits


def run_sudoku_track(steps: int, batch_size: int, seed: int) -> dict:
    splits = load_or_build_sudoku_splits("runs/sudoku_splits_v1.npz")
    puz_tr = splits["train"]["puzzles"]
    sol_tr = splits["train"]["solutions"] - 1

    mx.random.seed(seed)
    rng = np.random.default_rng(seed)
    model = TitansLoopedSudoku()
    n_params = count_parameters(model)
    opt = PolarExpressANVIL(muon_lr=0.022, adam_lr=1.8e-3, weight_decay=0.015)
    ema = TailEMA(decay=0.985)
    warmup_steps = max(40, int(0.05 * steps))
    ema_start = int(0.75 * steps)

    def ce_bw(logits: mx.array, targets: mx.array, is_blank: mx.array) -> mx.array:
        return mx.mean(nn.losses.cross_entropy(logits, targets, reduction="none") * (1.0 + 2.0 * is_blank))

    def loss_fn(m, xb, yb, blank_m, wk: int):
        _, traj, fp = m(xb, n_loops=6, warmup_loops=wk, return_trajectory=True)
        l = 0.55 * ce_bw(traj[-1], yb, blank_m) + 0.30 * ce_bw(traj[-2], yb, blank_m) + 0.15 * ce_bw(traj[-3], yb, blank_m)
        return l + 0.05 * fp

    vg = nn.value_and_grad(model, loss_fn)
    t0 = time.perf_counter()
    print(f"\n[TRACK 2: TITANS-LOOP SUDOKU D0] params={n_params:,} | steps={steps}", flush=True)
    final_loss = 0.0
    for step in range(1, steps + 1):
        if step <= warmup_steps:
            lr_scale = step / warmup_steps
        else:
            prog = (step - warmup_steps) / max(1, steps - warmup_steps)
            lr_scale = 0.08 + 0.92 * 0.5 * (1.0 + math.cos(math.pi * prog))
        idx = rng.integers(0, len(puz_tr), size=batch_size)
        xb_np = puz_tr[idx]
        wk = int(rng.integers(4, 21))
        loss, grads = vg(
            model, mx.array(xb_np), mx.array(sol_tr[idx]), mx.array((xb_np == 0).astype(np.float32)), wk
        )
        opt.update(model, grads, lr_scale=lr_scale)
        if step >= ema_start:
            ema.update(model)
        mx.eval(loss, model.parameters())
        final_loss = float(loss.item())
        if step in (1, 400, 800, 1200, 1600, steps):
            print(f"  [titans-sudoku] step {step:4d}/{steps} | loss={final_loss:.5f} | {time.perf_counter()-t0:.1f}s", flush=True)

    ema.apply(model)
    mx.eval(model.parameters())
    train_sec = round(time.perf_counter() - t0, 2)
    model.save_weights("runs/pre_nano_022_titans_sudoku.safetensors")

    def eval_sud(puz, sol, k: int, disable_memory: bool = False):
        preds, dh_l, sp_l, ent_l, mc_l = [], [], [], [], []
        for s in range(0, len(puz), 64):
            xb = mx.array(puz[s : s + 64])
            lg, dh, sp, _ = model(xb, n_loops=k, return_diagnostics=True, disable_memory=disable_memory)
            pr = mx.softmax(lg, axis=-1)
            pc = mx.clip(pr, 1e-6, 1.0)
            ent = -mx.mean(mx.sum(pc * mx.log(pc), axis=-1), axis=-1)
            mc = 1.0 - mx.min(mx.max(pr, axis=-1), axis=-1)
            pd = mx.argmax(pr, axis=-1) + 1
            mx.eval(pd, dh, sp, ent, mc)
            preds.append(np.asarray(pd, dtype=np.int32))
            dh_l.append(np.asarray(dh, dtype=np.float32))
            sp_l.append(np.asarray(sp, dtype=np.float32))
            ent_l.append(np.asarray(ent, dtype=np.float32))
            mc_l.append(np.asarray(mc, dtype=np.float32))
        pd_all = np.concatenate(preds)
        m = verify_sudoku_exact(puz, sol, pd_all) if sol is not None else {}
        return m, {
            "pred_digits": pd_all,
            "dh_last": np.concatenate(dh_l),
            "mem_surprise": np.concatenate(sp_l),
            "u_ent": np.concatenate(ent_l),
            "u_minc": np.concatenate(mc_l),
        }

    loop_eval = {"id": {}, "ood_hard": {}}
    for k in (8, 16, 32, 48, 64):
        for sname in ("id", "ood_hard"):
            m, _ = eval_sud(splits[sname]["puzzles"], splits[sname]["solutions"], k=k, disable_memory=False)
            loop_eval[sname][str(k)] = m
        print(
            f"  [TITANS-SUDOKU D0 K={k:2d}] ID={loop_eval['id'][str(k)]['exact_board_acc']*100:5.1f}% | "
            f"OOD-Hard={loop_eval['ood_hard'][str(k)]['exact_board_acc']*100:5.1f}% "
            f"(blank={loop_eval['ood_hard'][str(k)]['blank_cell_acc']*100:5.1f}%)",
            flush=True,
        )

    # Causal Zero-Write Ablation at K=64 (M_k ON vs OFF on the EXACT SAME checkpoint!)
    ablation_k64 = {}
    for sname in ("id", "ood_hard"):
        m_off, _ = eval_sud(splits[sname]["puzzles"], splits[sname]["solutions"], k=64, disable_memory=True)
        ablation_k64[sname] = {
            "mem_on": loop_eval[sname]["64"]["exact_board_acc"],
            "mem_off": m_off["exact_board_acc"],
            "delta_pp": round((loop_eval[sname]["64"]["exact_board_acc"] - m_off["exact_board_acc"]) * 100.0, 2),
        }
    print("  [SUDOKU CAUSAL ABLATION K=64 (M_k ON vs OFF)]:", json.dumps(ablation_k64), flush=True)

    # Blind 436-board v1.2 PARALLAX scoring (pure single-pass D0, ZERO search!)
    base = pathlib.Path("runs/upstream_v1_2")
    pairs = parse_pairs(base / "pairs.txt")
    strata = json.loads((base / "strata.json").read_text())
    cases_by_src = {c["source"]: c for c in strata["cases"]}
    bstrs = [s for p in pairs for s in (p["sol_str"], p["imp_str"])]
    perm = np.random.default_rng(4218).permutation(436)
    shuf_strs = [bstrs[i] for i in perm]
    shuf_boards = np.array([[int(c) for c in s] for s in shuf_strs], dtype=np.int32)
    masks = {
        "all_218": np.arange(218),
        "review_212": np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["review"][:2] == ["stall", "stall"]]),
        "singles_19": np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["singles"][:2] == ["stall", "stall"]]),
        "hall_7": np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["hall"][:2] == ["stall", "stall"]]),
        "intersection_6": np.array([i for i, p in enumerate(pairs) if cases_by_src[p["source"]]["hall"][:2] == ["stall", "stall"] and p["source"] != 405]),
    }

    _, arrs = eval_sud(shuf_boards, None, k=48, disable_memory=False)
    u_std = arrs["u_ent"] + 0.35 * arrs["u_minc"]
    u_surp_comb = u_std + 0.25 * arrs["mem_surprise"] + 0.25 * arrs["dh_last"]
    blind_sigs = {}
    print("  [BLIND v1.2 SINGLE-PASS D0 (K=48, ZERO SEARCH)]:", flush=True)
    for sname, sarr in [
        ("u_std", u_std),
        ("mem_surprise_only", arrs["mem_surprise"]),
        ("dh_last_only", arrs["dh_last"]),
        ("u_plus_surprise_dh", u_surp_comb),
    ]:
        st, _, _, _ = grade_blind_dict(pairs, masks, shuf_strs, arrs["pred_digits"], sarr)
        blind_sigs[sname] = st
        sa, s19, s7, s6 = st["all_218"], st["singles_19"], st["hall_7"], st["intersection_6"]
        print(
            f"    {sname:<20s} | All218: {sa['solved']:3d}/218 {sa['win_rate_half_ties']*100:5.1f}% ({sa['auroc']:.4f}) | "
            f"Sng19: {s19['solved']:2d}/19 {s19['win_rate_half_ties']*100:5.1f}% ({s19['auroc']:.4f}) | H7={s7['wins']}/7 I6={s6['wins']}/6",
            flush=True,
        )

    return {
        "params": n_params,
        "steps": steps,
        "train_sec": train_sec,
        "final_loss": round(final_loss, 5),
        "loop_eval": loop_eval,
        "causal_ablation_k64": ablation_k64,
        "blind_v1_2_d0": blind_sigs,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rocket-steps", type=int, default=1600)
    ap.add_argument("--sudoku-steps", type=int, default=2000)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    t0 = time.perf_counter()
    rk = run_rocket_track(args.rocket_steps, args.batch_size, args.seed)
    sk = run_sudoku_track(args.sudoku_steps, args.batch_size, args.seed)

    # Gate checks (exact prereg/PRE-NANO-022.yaml!)
    rk_hard_k = {int(k): v["safe_landing_rate"] for k, v in rk["loop_eval"]["ood_hard"].items()}
    rk_peak = max(rk_hard_k.values())
    rk_k24 = rk_hard_k[24]
    rk_px_min = min(rk["physical_parallax"][s]["abort_score"]["auroc"] for s in ("id", "ood_med", "ood_hard"))
    sk_best_hard = max(v["exact_board_acc"] for v in sk["loop_eval"]["ood_hard"].values())
    sk_v12_solved = sk["blind_v1_2_d0"]["u_std"]["all_218"]["solved"]
    causal_drop = max(
        rk["causal_ablation_k16"]["ood_hard"]["delta_pp"],
        sk["causal_ablation_k64"]["ood_hard"]["delta_pp"],
    )
    surp_sk_au = sk["blind_v1_2_d0"]["mem_surprise_only"]["all_218"]["auroc"]
    surp_rk_au = max(rk["physical_parallax"][s]["mem_surprise_only"]["auroc"] for s in ("id", "ood_med", "ood_hard"))

    gates = {
        "gate1_rocket_deep_loop_cure": bool(rk_k24 >= 0.9275 and (rk_peak - rk_k24) <= 0.02 and rk_px_min >= 0.995),
        "gate2_sudoku_single_pass_gain": bool(sk_best_hard >= 0.464 and sk_v12_solved > 122),
        "gate3_causal_scratchpad_usage": bool(causal_drop >= 2.0),
        "gate4_surprise_parallax_signal": bool(surp_sk_au > 0.65 or surp_rk_au > 0.70),
    }
    gates["all_pass"] = all(gates.values())

    report = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "prereg_id": "PRE-NANO-022",
        "hypothesis": "H-NANO-008",
        "total_sec": round(time.perf_counter() - t0, 2),
        "rocket": rk,
        "sudoku": sk,
        "gates": gates,
    }
    out_p = pathlib.Path("runs/pre_nano_022_titans_loop_results.json")
    out_p.write_text(json.dumps(report, indent=2))
    print(f"\nSaved {out_p} | total_sec={report['total_sec']}s", flush=True)
    print("GATES:", json.dumps(gates, indent=2), flush=True)


if __name__ == "__main__":
    main()
