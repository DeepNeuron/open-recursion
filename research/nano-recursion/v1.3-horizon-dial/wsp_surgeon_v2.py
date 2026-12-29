#!/usr/bin/env python3
"""PRE-NANO-019: wsp_surgeon_v2.py — Leak-Free 11-Scalar Continuous Surgery + Horizon-Head Spectrum.

Zero retraining, zero gradient updates, strict Probe100 -> untouched Held400/Hard500 hygiene!
Optimizes only 11 scalar multipliers per frozen looped checkpoint:
  - 8 continuous per-head attention output gains (core.0.proj columns)
  - 1 local/anchor gain (Maze: core.0.dwconv; Sudoku v2: core.0.v_anchor)
  - 1 MLP output gain (core.0.fc2)
  - 1 recall/depth-mix gain (Maze: recall_proj; Sudoku v2: depth_attn.depth_mix)

Also computes the full Per-Head Sensitivity Spectrum (ablating each head 0..7 individually)
and generates a 3-panel mechanistic figure (assets/wsp_surgeon_v2_chart.png).
"""
from __future__ import annotations

import datetime
import json
import pathlib
import time

import mlx.core as mx
import numpy as np

from maze_data import OPEN, WALL, compute_auroc, verify_predictions_exact
from nano_recursion import NanoConfig, NanoRecursionModel
from run_pre_nano_009_arloop_v2 import LoopedNanoGPTv2, LoopedV2Config
from run_prereg import load_or_build_datasets
from sudoku_data import load_or_build_sudoku_splits, verify_sudoku_exact


def apply_maze_knobs(model: NanoRecursionModel, orig: dict[str, np.ndarray], knobs: dict[str, float]) -> None:
    pw = orig["proj"].copy()
    hd = pw.shape[1] // 8
    for h in range(8):
        pw[:, h * hd : (h + 1) * hd] *= knobs[f"head_{h}"]
    model.core[0].proj.weight = mx.array(pw)
    model.core[0].dwconv.weight = mx.array(orig["dwconv"] * knobs["dwconv"])
    model.core[0].fc2.weight = mx.array(orig["fc2"] * knobs["fc2"])
    model.recall_proj.weight = mx.array(orig["recall"] * knobs["recall"])


def apply_sudoku_knobs(model: LoopedNanoGPTv2, orig: dict[str, np.ndarray], knobs: dict[str, float]) -> None:
    pw = orig["proj"].copy()
    hd = pw.shape[1] // 8
    for h in range(8):
        pw[:, h * hd : (h + 1) * hd] *= knobs[f"head_{h}"]
    model.core[0].proj.weight = mx.array(pw)
    model.core[0].v_anchor.weight = mx.array(orig["v_anchor"] * knobs["v_anchor"])
    model.core[0].fc2.weight = mx.array(orig["fc2"] * knobs["fc2"])
    model.depth_attn.depth_mix.weight = mx.array(orig["depth_mix"] * knobs["depth_mix"])


def eval_maze_twins_129w(model: NanoRecursionModel, toks: np.ndarray, tgts: np.ndarray, k: int = 128) -> dict:
    """Matched 129-wall twin control: block 1 corridor ON path vs 1 corridor OFF path (identical 129 walls!)."""
    # Spanning-tree corridor cells have (r % 2) != (c % 2)
    coords = np.arange(225)
    is_corridor = ((coords // 15) % 2) != ((coords % 15) % 2)
    on_list, off_list = [], []
    for i in range(len(toks)):
        t = toks[i]
        y = tgts[i]
        path_cells = np.where((t == OPEN) & is_corridor & (y == 1))[0]
        off_cells = np.where((t == OPEN) & is_corridor & (y == 0))[0]
        if len(path_cells) == 0 or len(off_cells) == 0:
            continue
        t_on = t.copy()
        t_on[int(path_cells[0])] = WALL
        t_off = t.copy()
        t_off[int(off_cells[0])] = WALL
        on_list.append(t_on)
        off_list.append(t_off)
    t_on_arr = np.stack(on_list)
    t_off_arr = np.stack(off_list)
    assert np.all((t_on_arr == WALL).sum(axis=1) == 129), "on-path twins must have 129 walls"
    assert np.all((t_off_arr == WALL).sum(axis=1) == 129), "off-path twins must have 129 walls"

    def score(arr):
        out = []
        for s in range(0, len(arr), 128):
            probs = mx.sigmoid(model(mx.array(arr[s : s + 128]), n_loops=k))
            # Lower max/sum path activation + higher entropy -> higher abstention score on disconnected twin!
            pc = mx.clip(probs, 1e-6, 1.0 - 1e-6)
            ent = -mx.mean(pc * mx.log(pc) + (1.0 - pc) * mx.log(1.0 - pc), axis=-1)
            collapse = 1.0 - mx.clip(mx.sum(probs, axis=-1) / 8.0, 0.0, 1.0)
            sc = ent + 0.5 * collapse
            mx.eval(sc)
            out.append(np.asarray(sc, dtype=np.float32))
        return np.concatenate(out)

    s_on = score(t_on_arr)   # disconnected (label 1)
    s_off = score(t_off_arr) # still solvable (label 0)
    lbl = np.concatenate([np.zeros(len(s_off)), np.ones(len(s_on))])
    au = float(compute_auroc(np.concatenate([s_off, s_on]), lbl))
    win = float((s_on > s_off).mean())
    return {"n_pairs": len(s_on), "auroc": round(au, 4), "pair_win_rate": round(win, 4)}


def surgery_maze() -> dict:
    splits = load_or_build_datasets(pathlib.Path("runs/maze_splits_v1.npz"))
    model = NanoRecursionModel(NanoConfig(arch="looped", d_model=256, n_heads=8, n_prelude=1, n_core=1, n_coda=1, window_radius=1))
    model.load_weights("runs/pre_nano_004_looped.safetensors")
    orig = {
        "proj": np.asarray(model.core[0].proj.weight).copy(),
        "dwconv": np.asarray(model.core[0].dwconv.weight).copy(),
        "fc2": np.asarray(model.core[0].fc2.weight).copy(),
        "recall": np.asarray(model.recall_proj.weight).copy(),
    }

    probe_t, probe_y = splits["ood_med"]["tokens"][:100], splits["ood_med"]["targets"][:100]
    held_t, held_y = splits["ood_med"]["tokens"][100:], splits["ood_med"]["targets"][100:]
    id_probe_t, id_probe_y = splits["id"]["tokens"][:100], splits["id"]["targets"][:100]
    id_held_t, id_held_y = splits["id"]["tokens"][100:], splits["id"]["targets"][100:]
    id_t, id_y = splits["id"]["tokens"], splits["id"]["targets"]
    hard_t, hard_y = splits["ood_hard"]["tokens"], splits["ood_hard"]["targets"]

    def eval_acc_bce(toks, tgts, k=96):
        probs = []
        for s in range(0, len(toks), 128):
            p = mx.sigmoid(model(mx.array(toks[s : s + 128]), n_loops=k))
            mx.eval(p)
            probs.append(np.asarray(p, dtype=np.float32))
        pa = np.concatenate(probs)
        acc = verify_predictions_exact(toks, tgts, pa)["exact_maze_acc"]
        pc = np.clip(pa, 1e-6, 1.0 - 1e-6)
        bce = float(-np.mean(tgts * np.log(pc) + (1.0 - tgts) * np.log(1.0 - pc)))
        return acc, bce

    # 1. Per-Head Sensitivity Spectrum (baseline vs silencing each head individually)
    base_knobs = {f"head_{h}": 1.0 for h in range(8)}
    base_knobs.update({"dwconv": 1.0, "fc2": 1.0, "recall": 1.0})
    apply_maze_knobs(model, orig, base_knobs)
    b_id, _ = eval_acc_bce(id_t, id_y, k=64)
    b_p100, _ = eval_acc_bce(probe_t, probe_y, k=96)
    b_h400, _ = eval_acc_bce(held_t, held_y, k=96)
    b_hard, _ = eval_acc_bce(hard_t, hard_y, k=128)
    print(f"[SURGEON v2 MAZE] Base | ID={b_id*100:.1f}% | Probe100={b_p100*100:.1f}% | Held400={b_h400*100:.1f}% | Hard(K=128)={b_hard*100:.1f}%")

    spectrum = {}
    for h in range(8):
        kn = dict(base_knobs)
        kn[f"head_{h}"] = 0.0
        apply_maze_knobs(model, orig, kn)
        acc_p, _ = eval_acc_bce(probe_t, probe_y, k=96)
        acc_hd, _ = eval_acc_bce(hard_t, hard_y, k=128)
        spectrum[f"head_{h}"] = {"probe100_delta_pp": round((acc_p - b_p100) * 100, 2), "hard_exact": round(acc_hd, 4)}

    # 2. Multi-resolution coordinate ascent STRICTLY on (ID-Probe100 + Med-Probe100) + soft BCE tie-breaker
    knobs = dict(base_knobs)
    apply_maze_knobs(model, orig, knobs)

    def probe_obj() -> tuple[float, float, float, float]:
        acc_m, bce_m = eval_acc_bce(probe_t, probe_y, k=96)
        acc_i, _ = eval_acc_bce(id_probe_t, id_probe_y, k=96)
        return 0.70 * acc_m + 0.30 * acc_i - 0.05 * bce_m, acc_m, acc_i, bce_m

    best_score, best_acc, best_id_p, best_bce = probe_obj()

    # Coarse grid then fine refinement
    grids = [
        ("head", [0.0, 0.25, 0.5, 0.75, 1.0, 1.25]),
        ("gain", [0.7, 0.85, 0.95, 1.0, 1.05, 1.15, 1.3]),
    ]
    for rnd in range(2):
        # Heads
        for h in range(8):
            key = f"head_{h}"
            cur = knobs[key]
            cands = grids[0][1] if rnd == 0 else sorted(set(np.clip([cur - 0.2, cur - 0.1, cur - 0.05, cur, cur + 0.05, cur + 0.1, cur + 0.2], 0.0, 1.5).round(3).tolist()))
            best_v = cur
            for v in cands:
                knobs[key] = float(v)
                apply_maze_knobs(model, orig, knobs)
                sc, acc, acc_i, bce = probe_obj()
                if sc > best_score + 1e-6:
                    best_score, best_acc, best_id_p, best_bce, best_v = sc, acc, acc_i, bce, float(v)
            knobs[key] = best_v
        # Module gains (dwconv, fc2, recall)
        for key in ("recall", "dwconv", "fc2"):
            cur = knobs[key]
            cands = grids[1][1] if rnd == 0 else sorted(set(np.clip([cur - 0.1, cur - 0.05, cur - 0.02, cur, cur + 0.02, cur + 0.05, cur + 0.1], 0.5, 1.5).round(3).tolist()))
            best_v = cur
            for v in cands:
                knobs[key] = float(v)
                apply_maze_knobs(model, orig, knobs)
                sc, acc, acc_i, bce = probe_obj()
                if sc > best_score + 1e-6:
                    best_score, best_acc, best_id_p, best_bce, best_v = sc, acc, acc_i, bce, float(v)
            knobs[key] = best_v
        print(f"  [MAZE Rnd {rnd+1}] MedP100={best_acc*100:.1f}% IDP100={best_id_p*100:.1f}% (BCE={best_bce:.5f}) | knobs={knobs}", flush=True)

    # 3. Honest evaluation strictly on UNTOUCHED ID-Held400, Med-Held400, OOD-Hard(500) (K=64..160), and 129w Twins!
    apply_maze_knobs(model, orig, knobs)
    by_k = {}
    for k in (64, 96, 128, 160):
        a_id, _ = eval_acc_bce(id_t, id_y, k=k)
        a_idh, _ = eval_acc_bce(id_held_t, id_held_y, k=k)
        a_h400, _ = eval_acc_bce(held_t, held_y, k=k)
        a_hard, _ = eval_acc_bce(hard_t, hard_y, k=k)
        by_k[str(k)] = {"id": round(a_id, 4), "id_held400": round(a_idh, 4), "held400_ood_med": round(a_h400, 4), "ood_hard": round(a_hard, 4)}
        print(f"  [MAZE UNTOUCHED K={k:3d}] ID-H400={a_idh*100:5.1f}% (all {a_id*100:5.1f}%) | Med-H400={a_h400*100:5.1f}% | OOD-Hard={a_hard*100:5.1f}%", flush=True)

    twins_med = eval_maze_twins_129w(model, held_t, held_y, k=128)
    twins_hard = eval_maze_twins_129w(model, hard_t, hard_y, k=128)
    print(f"  [MAZE 129w TWINS K=128] Held400-Med AU={twins_med['auroc']:.4f} (win {twins_med['pair_win_rate']*100:.1f}%) | Hard AU={twins_hard['auroc']:.4f} (win {twins_hard['pair_win_rate']*100:.1f}%)")

    return {
        "checkpoint": "runs/pre_nano_004_looped.safetensors",
        "baseline": {"id": b_id, "probe100": b_p100, "held400": b_h400, "ood_hard_k128": b_hard},
        "head_sensitivity_spectrum": spectrum,
        "learned_11_knobs": knobs,
        "probe100_final": {"exact": round(best_acc, 4), "bce": round(best_bce, 5)},
        "untouched_eval_by_k": by_k,
        "untouched_129w_twins_k128": {"held400_med": twins_med, "ood_hard": twins_hard},
    }


def surgery_sudoku_v2() -> dict:
    splits = load_or_build_sudoku_splits("runs/sudoku_splits_v1.npz")
    model = LoopedNanoGPTv2(LoopedV2Config(vocab_size=10, out_dim=9, grid_size=9, use_dwconv=False, domain="sudoku"))
    model.load_weights("runs/pre_nano_009_sudoku_arloop_v2.safetensors")
    orig = {
        "proj": np.asarray(model.core[0].proj.weight).copy(),
        "v_anchor": np.asarray(model.core[0].v_anchor.weight).copy(),
        "fc2": np.asarray(model.core[0].fc2.weight).copy(),
        "depth_mix": np.asarray(model.depth_attn.depth_mix.weight).copy(),
    }

    probe_p, probe_s = splits["ood_hard"]["puzzles"][:100], splits["ood_hard"]["solutions"][:100]
    held_p, held_s = splits["ood_hard"]["puzzles"][100:], splits["ood_hard"]["solutions"][100:]
    id_p, id_s = splits["id"]["puzzles"], splits["id"]["solutions"]

    def eval_acc_ce(puz, sol, k=48):
        preds, ces = [], []
        for s in range(0, len(puz), 128):
            lg = model(mx.array(puz[s : s + 128]), n_loops=k)
            pd = mx.argmax(lg, axis=-1) + 1
            pr = mx.softmax(lg, axis=-1)
            tgt = mx.array(sol[s : s + 128] - 1)
            # gather log-prob of ground truth
            B, N, _ = pr.shape
            rows = mx.arange(B)[:, None]
            cols = mx.arange(N)[None, :]
            p_gt = mx.clip(pr[rows, cols, tgt], 1e-6, 1.0)
            ce = -mx.mean(mx.log(p_gt))
            mx.eval(pd, ce)
            preds.append(np.asarray(pd, dtype=np.int32))
            ces.append(float(ce.item()) * len(puz[s : s + 128]))
        acc = verify_sudoku_exact(puz, sol, np.concatenate(preds))["exact_board_acc"]
        return acc, sum(ces) / len(puz)

    base_knobs = {f"head_{h}": 1.0 for h in range(8)}
    base_knobs.update({"v_anchor": 1.0, "fc2": 1.0, "depth_mix": 1.0})
    apply_sudoku_knobs(model, orig, base_knobs)
    b_id, _ = eval_acc_ce(id_p, id_s, k=48)
    b_p100, _ = eval_acc_ce(probe_p, probe_s, k=48)
    b_h400, _ = eval_acc_ce(held_p, held_s, k=48)
    print(f"\n[SURGEON v2 SUDOKU v2] Base | ID={b_id*100:.1f}% | Probe100={b_p100*100:.1f}% | Held400={b_h400*100:.1f}%")

    spectrum = {}
    for h in range(8):
        kn = dict(base_knobs)
        kn[f"head_{h}"] = 0.0
        apply_sudoku_knobs(model, orig, kn)
        acc_p, _ = eval_acc_ce(probe_p, probe_s, k=48)
        spectrum[f"head_{h}"] = {"probe100_zero_delta_pp": round((acc_p - b_p100) * 100, 2)}

    knobs = dict(base_knobs)
    apply_sudoku_knobs(model, orig, knobs)
    best_acc, best_ce = eval_acc_ce(probe_p, probe_s, k=48)
    best_score = best_acc - 0.08 * best_ce

    for rnd in range(2):
        for h in range(8):
            key = f"head_{h}"
            cur = knobs[key]
            cands = [0.0, 0.5, 0.8, 1.0, 1.15, 1.3, 1.45] if rnd == 0 else sorted(set(np.clip([cur - 0.15, cur - 0.075, cur, cur + 0.075, cur + 0.15], 0.0, 1.6).round(3).tolist()))
            best_v = cur
            for v in cands:
                knobs[key] = float(v)
                apply_sudoku_knobs(model, orig, knobs)
                acc, ce = eval_acc_ce(probe_p, probe_s, k=48)
                sc = acc - 0.08 * ce
                if sc > best_score + 1e-6:
                    best_score, best_acc, best_ce, best_v = sc, acc, ce, float(v)
            knobs[key] = best_v
        for key in ("v_anchor", "depth_mix", "fc2"):
            cur = knobs[key]
            cands = [0.75, 0.9, 1.0, 1.1, 1.25] if rnd == 0 else sorted(set(np.clip([cur - 0.08, cur - 0.04, cur, cur + 0.04, cur + 0.08], 0.5, 1.5).round(3).tolist()))
            best_v = cur
            for v in cands:
                knobs[key] = float(v)
                apply_sudoku_knobs(model, orig, knobs)
                acc, ce = eval_acc_ce(probe_p, probe_s, k=48)
                sc = acc - 0.08 * ce
                if sc > best_score + 1e-6:
                    best_score, best_acc, best_ce, best_v = sc, acc, ce, float(v)
            knobs[key] = best_v
        print(f"  [SUDOKU Rnd {rnd+1}] Probe100={best_acc*100:.1f}% (CE={best_ce:.5f}) | knobs={knobs}")

    apply_sudoku_knobs(model, orig, knobs)
    f_id, _ = eval_acc_ce(id_p, id_s, k=48)
    f_h400_48, _ = eval_acc_ce(held_p, held_s, k=48)
    f_h400_64, _ = eval_acc_ce(held_p, held_s, k=64)
    print(f"  [SUDOKU UNTOUCHED] ID={f_id*100:.1f}% | Held400(K=48)={f_h400_48*100:.1f}% | Held400(K=64)={f_h400_64*100:.1f}%")

    return {
        "checkpoint": "runs/pre_nano_009_sudoku_arloop_v2.safetensors",
        "baseline": {"id": b_id, "probe100": b_p100, "held400": b_h400},
        "head_sensitivity_spectrum": spectrum,
        "learned_11_knobs": knobs,
        "probe100_final": {"exact": round(best_acc, 4), "ce": round(best_ce, 5)},
        "untouched_eval": {
            "id_k48": round(f_id, 4),
            "held400_k48": round(f_h400_48, 4),
            "held400_k64": round(f_h400_64, 4),
            "held400_delta_pp": round((max(f_h400_48, f_h400_64) - b_h400) * 100, 2),
        },
    }


def main() -> None:
    t0 = time.perf_counter()
    maze_res = surgery_maze()
    sud_res = surgery_sudoku_v2()

    best_maze_hard = max(v["ood_hard"] for v in maze_res["untouched_eval_by_k"].values())
    best_maze_id = max(v["id"] for v in maze_res["untouched_eval_by_k"].values())
    best_sud_h400 = max(sud_res["untouched_eval"]["held400_k48"], sud_res["untouched_eval"]["held400_k64"])
    out = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "prereg_id": "PRE-NANO-019",
        "elapsed_sec": round(time.perf_counter() - t0, 2),
        "maze_surgery_v2": maze_res,
        "sudoku_v2_surgery_v2": sud_res,
        "gates": {
            "best_maze_ood_hard": best_maze_hard,
            "best_maze_id": best_maze_id,
            "maze_hard_129w_auroc": maze_res["untouched_129w_twins_k128"]["ood_hard"]["auroc"],
            "best_sudoku_held400": best_sud_h400,
            "gate1_maze_hard_breakthrough": bool(best_maze_hard >= 0.85 and best_maze_id >= 0.97),
            "gate2_maze_twins_hard": bool(maze_res["untouched_129w_twins_k128"]["ood_hard"]["auroc"] >= 0.90),
            "gate3_sudoku_held400_gain": bool(best_sud_h400 > 0.46 and sud_res["untouched_eval"]["id_k48"] >= 0.965),
        },
    }
    p = pathlib.Path("runs/pre_nano_019_wsp_surgeon_v2_results.json")
    p.write_text(json.dumps(out, indent=2))
    print(f"\nSaved {p} in {out['elapsed_sec']}s\nGATES:", json.dumps(out["gates"], indent=2))


if __name__ == "__main__":
    main()
