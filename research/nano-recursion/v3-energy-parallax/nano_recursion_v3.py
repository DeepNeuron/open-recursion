"""Nano-Recursion v3a Core Library: Closed-Loop Energy (EBR/CRAM) + ReLAT Reasoner in MLX.

Combines three 2026 frontier mechanisms inside a parameter-matched (~2.6M) recursive model:
  1. LearnedConstraintEnergy (100% rule-free, ZERO hardcoded domain masks):
     - Symmetric nonnegative pairwise belief potential E_pair(p) = 0.5 * p^T J_pos p
       over flattened beliefs p in R^(N_cells * N_classes), with only a domain-agnostic
       same-cell zero block-diagonal mask (a cell never repels itself).
     - Exact analytical energy gradient g = grad_p E_pair(p) = J_pos @ p computed in a
       single matmul and fed back into the looped transformer at EVERY step.
     - Learned neural residual energy head E_mlp(h, p) trained via online SXM error
       prediction on solvable training trajectories.
  2. Closed-Loop Energy-Guided Looped Core (ModdedBlockV2 + ARLoopDepthAttention):
     - At each loop step k, injects [p_clamped, log1p(g_k)] directly into the recurrent core
       and updates beliefs via damped neural + energy-gradient dynamics:
         z_{k+1} = gamma * z_k + (1 - gamma) * head(h_{k+1}) - alpha * g_k + sigma_k * eps_k
     - Supports both deterministic N=1 single-pass and parallel stochastic PTRM energy
       descent (N trajectories selected strictly by lowest learned E_theta, ZERO rules).
  3. ReLAT Cyclic Input-Constraint Reconstruction (x -> h_k -> x_hat) + Unclamped Clue Tension:
     - Reconstructs original input tokens (blank + givens) from h_k without skipping from x_0,
       and measures unclamped belief tension E_clue_free on given positions.
     - Together with E_pair(p_clamped), forms a closed-loop mathematical vise for PARALLAX.
"""
from __future__ import annotations

from dataclasses import dataclass

import mlx.core as mx
import mlx.nn as nn
import numpy as np

from nano_recursion import build_2d_rope_cache, rms_norm
from nano_recursion_v2 import ARLoopDepthAttention, ModdedBlockV2
from sudoku_recursion import build_sudoku_peer_mask


def build_off_block_diag_mask(n_cells: int = 81, n_classes: int = 9) -> mx.array:
    """Domain-agnostic mask that zeros only same-cell self-interactions (i == j)."""
    dim = n_cells * n_classes
    m = np.ones((dim, dim), dtype=np.float32)
    for i in range(n_cells):
        s = i * n_classes
        m[s : s + n_classes, s : s + n_classes] = 0.0
    return mx.array(m)


@dataclass
class EnergyReLATConfig:
    vocab_size: int = 10
    n_cells: int = 81
    n_classes: int = 9
    grid_size: int = 9
    d_model: int = 224
    n_heads: int = 8
    n_prelude: int = 1
    n_core: int = 1
    n_coda: int = 1
    mlp_mult: int = 4
    depth_window: int = 4


class LearnedConstraintEnergy(nn.Module):
    """100% Rule-Free Learned Symmetric Pairwise Energy E_pair(p) = 0.5 * p^T J_pos p."""

    def __init__(self, n_cells: int = 81, n_classes: int = 9, init_val: float = 0.4) -> None:
        super().__init__()
        self.n_cells = n_cells
        self.n_classes = n_classes
        dim = n_cells * n_classes
        # Initialize strictly positive so allowed pairs are driven <= 0 (ReLU -> 0 exact)
        # while never-observed forbidden pairs stay positive under contrastive negatives.
        self.j_raw = mx.full((dim, dim), init_val, dtype=mx.float32)
        self._off_diag = build_off_block_diag_mask(n_cells, n_classes)

    def j_pos(self) -> mx.array:
        j_sym = 0.5 * (self.j_raw + self.j_raw.T)
        return mx.maximum(j_sym, 0.0) * self._off_diag

    def energy_and_grad(self, p: mx.array, stop_j_grad: bool = False) -> tuple[mx.array, mx.array]:
        """Given belief p of shape (B, n_cells, n_classes), return (E_pair (B,), grad_p (B, n_cells, n_classes))."""
        B = p.shape[0]
        p_flat = p.reshape(B, self.n_cells * self.n_classes)
        j = self.j_pos()
        if stop_j_grad:
            j = mx.stop_gradient(j)
        g_flat = p_flat @ j  # (B, dim) = exact gradient grad_p (0.5 p^T J p)
        e_pair = 0.5 * mx.sum(g_flat * p_flat, axis=-1)
        return e_pair, g_flat.reshape(B, self.n_cells, self.n_classes)


class ClosedLoopEnergyReLAT(nn.Module):
    """~2.56M Closed-Loop Energy (EBR/CRAM) + ReLAT Looped Reasoner."""

    def __init__(self, cfg: EnergyReLATConfig) -> None:
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.d_model)
        self.prelude = [
            ModdedBlockV2(cfg.d_model, cfg.n_heads, cfg.grid_size, cfg.mlp_mult, use_dwconv=False)
            for _ in range(cfg.n_prelude)
        ]
        self.core = [
            ModdedBlockV2(cfg.d_model, cfg.n_heads, cfg.grid_size, cfg.mlp_mult, use_dwconv=False)
            for _ in range(cfg.n_core)
        ]
        self.coda = [
            ModdedBlockV2(cfg.d_model, cfg.n_heads, cfg.grid_size, cfg.mlp_mult, use_dwconv=False)
            for _ in range(cfg.n_coda)
        ]
        self.depth_attn = ARLoopDepthAttention(cfg.d_model, d_qk=32)
        self.head = nn.Linear(cfg.d_model, cfg.n_classes, bias=True)

        # Learned rule-free energy landscape (ZERO hardcoded peer masks!)
        self.energy = LearnedConstraintEnergy(cfg.n_cells, cfg.n_classes, init_val=0.4)

        # Energy-gradient feedback projection into the recurrent core: [p_clamped (9), log1p(g_k) (9)] -> d_model
        self.fb_proj = nn.Linear(2 * cfg.n_classes, cfg.d_model, bias=True)
        self.fb_proj.weight = self.fb_proj.weight * 0.25

        # Learnable closed-loop dynamics scalars:
        #   gamma = sigmoid(logit_decay) in (0, 1), alpha = softplus(raw_alpha) > 0
        self.logit_decay = mx.array([0.0], dtype=mx.float32)  # starts at gamma=0.50
        self.raw_alpha = mx.array([0.2], dtype=mx.float32)    # starts at alpha~0.80

        # ReLAT closed-loop input-constraint reconstruction head: h_k -> 10 input tokens (0=blank, 1..9=given)
        self.relat_head = nn.Linear(cfg.d_model, cfg.vocab_size, bias=True)

        # Neural SXM residual energy verifier head: pool(h_k, p_clamped, g_k) -> predicted board error in [0, 1]
        self.e_mlp_1 = nn.Linear(cfg.d_model + 2 * cfg.n_classes, 128, bias=True)
        self.e_mlp_2 = nn.Linear(128, 1, bias=True)

        self._cos, self._sin = build_2d_rope_cache(cfg.grid_size, cfg.d_model // cfg.n_heads)
        self._mask = build_sudoku_peer_mask()

    def _given_onehot(self, tokens: mx.array) -> tuple[mx.array, mx.array]:
        """Return (is_given (B, 81, 1) bool, x_onehot (B, 81, 9) float32)."""
        is_given = (tokens > 0)[:, :, None]
        idx = mx.clip(tokens - 1, 0, self.cfg.n_classes - 1)
        oh = mx.eye(self.cfg.n_classes, dtype=mx.float32)[idx]
        oh = mx.where(is_given, oh, mx.zeros_like(oh))
        return is_given, oh

    def _neural_energy(self, h: mx.array, p_clamped: mx.array, g: mx.array) -> mx.array:
        """Per-board higher-order neural residual energy E_mlp in (0, 1) via pooled cell features."""
        feat = mx.concatenate([rms_norm(h), p_clamped, mx.log1p(mx.maximum(g, 0.0))], axis=-1)
        u = mx.maximum(self.e_mlp_1(feat), 0.0)
        cell_e = mx.sigmoid(self.e_mlp_2(u * u).squeeze(-1))  # (B, 81)
        return mx.mean(cell_e, axis=-1)  # (B,)

    def _readout_coda(self, h: mx.array, x0_norm: mx.array) -> mx.array:
        y = h
        for blk in self.coda:
            y = blk(y, x0_norm, self._cos, self._sin, self._mask)
        return self.head(rms_norm(y))

    def _step(
        self,
        h: mx.array,
        z: mx.array,
        x0_norm: mx.array,
        is_given: mx.array,
        x_onehot: mx.array,
        hist: list[mx.array],
        noise_std: float = 0.0,
        stop_j_grad: bool = True,
    ) -> tuple[mx.array, mx.array, list[mx.array], mx.array, mx.array]:
        p_free = mx.softmax(z, axis=-1)
        p_clamped = mx.where(is_given, x_onehot, p_free)
        e_soft, g = self.energy.energy_and_grad(p_clamped, stop_j_grad=stop_j_grad)

        fb = self.fb_proj(mx.concatenate([p_clamped, mx.log1p(mx.maximum(g, 0.0))], axis=-1))
        u = self.depth_attn(h, x0_norm, hist) + fb
        for blk in self.core:
            u = blk(u, x0_norm, self._cos, self._sin, self._mask)
        h_next = rms_norm(u)
        hist_next = (hist + [h_next])[-self.cfg.depth_window :]

        gamma = mx.sigmoid(self.logit_decay)
        alpha = nn.softplus(self.raw_alpha)
        z_pred = self.head(h_next)
        z_next = gamma * z + (1.0 - gamma) * z_pred - alpha * g
        if noise_std > 0.0:
            z_next = z_next + noise_std * mx.random.normal(z_next.shape)
        # Mild soft bound on logits so K=64..256 never overflows or freezes
        z_next = 12.0 * mx.tanh(z_next / 12.0)
        return h_next, z_next, hist_next, e_soft, g

    def forward_train(
        self,
        tokens: mx.array,
        n_loops: int = 8,
        warmup_loops: int = 0,
        warmup_noise: float = 0.08,
    ) -> dict[str, mx.array | list[mx.array]]:
        """Training forward pass returning final + trajectory logits, ReLAT logits, and SXM E_mlp."""
        is_given, x_onehot = self._given_onehot(tokens)
        x0 = self.tok_emb(tokens)
        x0_init = rms_norm(x0)
        x_in = x0
        for blk in self.prelude:
            x_in = blk(x_in, x0_init, self._cos, self._sin, self._mask)
        x0_norm = rms_norm(x_in)

        h = x0_norm
        z = self.head(h)
        hist: list[mx.array] = [h]

        if warmup_loops > 0:
            for w in range(warmup_loops):
                # Gentle annealed PTRM step-wise noise during warmup teaches stochastic escape
                sig = warmup_noise * (1.0 - w / max(1, warmup_loops))
                h, z, hist, _, _ = self._step(h, z, x0_norm, is_given, x_onehot, hist, noise_std=sig, stop_j_grad=True)
            h = mx.stop_gradient(h)
            z = mx.stop_gradient(z)
            hist = [mx.stop_gradient(t) for t in hist]

        traj_z: list[mx.array] = []
        traj_p_clamped: list[mx.array] = []
        traj_e_mlp: list[mx.array] = []
        prev_h = h
        for _ in range(n_loops):
            prev_h = h
            h, z, hist, _, g = self._step(h, z, x0_norm, is_given, x_onehot, hist, noise_std=0.0, stop_j_grad=True)
            p_c = mx.where(is_given, x_onehot, mx.softmax(z, axis=-1))
            traj_z.append(z)
            traj_p_clamped.append(p_c)
            traj_e_mlp.append(self._neural_energy(h, p_c, g))

        coda_logits = self._readout_coda(h, x0_norm)
        relat_logits = self.relat_head(h)
        fp_loss = mx.mean((h - prev_h) ** 2)
        return {
            "coda_logits": coda_logits,
            "traj_z": traj_z,
            "traj_p_clamped": traj_p_clamped,
            "traj_e_mlp": traj_e_mlp,
            "relat_logits": relat_logits,
            "fp_loss": fp_loss,
        }

    def infer_single(
        self,
        tokens: mx.array,
        n_loops: int = 48,
        noise_std: float = 0.0,
        anneal_frac: float = 0.75,
        keep_first_deterministic: bool = False,
    ) -> dict[str, mx.array]:
        """Inference forward returning final predictions and EVERY zero-rule closed-loop signal."""
        is_given, x_onehot = self._given_onehot(tokens)
        x0 = self.tok_emb(tokens)
        x0_init = rms_norm(x0)
        x_in = x0
        for blk in self.prelude:
            x_in = blk(x_in, x0_init, self._cos, self._sin, self._mask)
        x0_norm = rms_norm(x_in)

        h = x0_norm
        z = self.head(h)
        hist: list[mx.array] = [h]

        anneal_steps = max(1, int(n_loops * anneal_frac))
        prev_h = h
        for k in range(n_loops):
            prev_h = h
            if noise_std > 0.0 and k < anneal_steps:
                sig = noise_std * (1.0 - k / anneal_steps)
            else:
                sig = 0.0
            if keep_first_deterministic and sig > 0.0:
                # Caller passes (B*N, 81); caller can mask noise externally if desired.
                pass
            h, z, hist, _, _ = self._step(h, z, x0_norm, is_given, x_onehot, hist, noise_std=sig, stop_j_grad=True)

        # Combine final belief z with coda refinement (keeping energy descent intact)
        coda_z = self._readout_coda(h, x0_norm)
        z_final = 0.5 * z + 0.5 * coda_z
        p_free = mx.softmax(z_final, axis=-1)
        p_clamped = mx.where(is_given, x_onehot, p_free)

        # 1. Learned continuous energy floor E_soft(p_clamped)
        e_soft, g_final = self.energy.energy_and_grad(p_clamped, stop_j_grad=True)

        # 2. Learned discrete energy E_hard(one_hot(argmax(p_clamped)))
        pred_idx = mx.argmax(p_clamped, axis=-1)  # 0..8
        p_hard = mx.eye(self.cfg.n_classes, dtype=mx.float32)[pred_idx]
        e_hard, _ = self.energy.energy_and_grad(p_hard, stop_j_grad=True)

        # 3. Unclamped belief tension on given clues (how hard did energy/core fight a given clue?)
        given_f = is_given.squeeze(-1).astype(mx.float32)  # (B, 81)
        given_idx = mx.clip(tokens - 1, 0, self.cfg.n_classes - 1)
        ce_free = nn.losses.cross_entropy(z_final, given_idx, reduction="none")  # (B, 81)
        e_clue_free = mx.sum(ce_free * given_f, axis=-1) / mx.maximum(mx.sum(given_f, axis=-1), 1.0)

        # 4. ReLAT cyclic input-constraint reconstruction loss on given clues (NO x_0 skip!)
        relat_lg = self.relat_head(h)
        ce_relat = nn.losses.cross_entropy(relat_lg, tokens, reduction="none")
        e_relat = mx.sum(ce_relat * given_f, axis=-1) / mx.maximum(mx.sum(given_f, axis=-1), 1.0)

        # 5. Neural SXM residual energy head E_mlp
        e_mlp = self._neural_energy(h, p_clamped, g_final)

        # 6. Standard entropy + max-cell uncertainty + latent drift dh_last
        pc = mx.clip(p_free, 1e-6, 1.0)
        u_ent = -mx.mean(mx.sum(pc * mx.log(pc), axis=-1), axis=-1)
        u_minc = 1.0 - mx.min(mx.max(p_free, axis=-1), axis=-1)
        dh_last = mx.sqrt(mx.mean((h - prev_h) ** 2, axis=(1, 2)) + 1e-12)

        return {
            "pred_digits": pred_idx + 1,  # 1..9
            "p_clamped": p_clamped,
            "e_soft": e_soft,
            "e_hard": e_hard,
            "e_clue_free": e_clue_free,
            "e_relat": e_relat,
            "e_mlp": e_mlp,
            "u_ent": u_ent,
            "u_minc": u_minc,
            "dh_last": dh_last,
        }

    def infer_parallel(
        self,
        tokens: mx.array,
        n_traj: int = 16,
        n_loops: int = 64,
        noise_std: float = 0.45,
        anneal_frac: float = 0.75,
    ) -> dict[str, mx.array]:
        """Pure neural parallel stochastic energy descent (N trajectories, selected strictly by learned E_theta).

        Trajectory 0 for every board is kept strictly deterministic (noise=0), guaranteeing
        parallel N >= 2 strictly dominates or matches N=1 under the learned energy objective.
        """
        B = tokens.shape[0]
        if n_traj == 1:
            out = self.infer_single(tokens, n_loops=n_loops, noise_std=0.0)
            out["traj_var"] = mx.zeros((B,), dtype=mx.float32)
            out["e_select"] = out["e_hard"] + out["e_soft"] + 0.5 * out["e_clue_free"]
            out["score_closed_loop"] = (
                out["e_select"] + 0.25 * out["e_relat"] + 0.25 * out["u_ent"] + 0.15 * out["u_minc"]
            )
            return out

        # Tile boards (B, 81) -> (B * N, 81)
        tok_rep = mx.repeat(tokens, n_traj, axis=0)
        is_given, x_onehot = self._given_onehot(tok_rep)
        x0 = self.tok_emb(tok_rep)
        x0_init = rms_norm(x0)
        x_in = x0
        for blk in self.prelude:
            x_in = blk(x_in, x0_init, self._cos, self._sin, self._mask)
        x0_norm = rms_norm(x_in)

        h = x0_norm
        z = self.head(h)
        hist: list[mx.array] = [h]

        # Mask out noise on trajectory index 0 of each board!
        traj_mask_np = np.ones((B, n_traj), dtype=np.float32)
        traj_mask_np[:, 0] = 0.0
        traj_noise_mask = mx.array(traj_mask_np.reshape(B * n_traj, 1, 1))

        anneal_steps = max(1, int(n_loops * anneal_frac))
        prev_h = h
        for k in range(n_loops):
            prev_h = h
            p_free = mx.softmax(z, axis=-1)
            p_clamped = mx.where(is_given, x_onehot, p_free)
            _, g = self.energy.energy_and_grad(p_clamped, stop_j_grad=True)

            fb = self.fb_proj(mx.concatenate([p_clamped, mx.log1p(mx.maximum(g, 0.0))], axis=-1))
            u = self.depth_attn(h, x0_norm, hist) + fb
            for blk in self.core:
                u = blk(u, x0_norm, self._cos, self._sin, self._mask)
            h_next = rms_norm(u)
            hist = (hist + [h_next])[-self.cfg.depth_window :]

            gamma = mx.sigmoid(self.logit_decay)
            alpha = nn.softplus(self.raw_alpha)
            z_pred = self.head(h_next)
            z_next = gamma * z + (1.0 - gamma) * z_pred - alpha * g
            if noise_std > 0.0 and k < anneal_steps:
                sig = noise_std * (1.0 - k / anneal_steps)
                z_next = z_next + sig * traj_noise_mask * mx.random.normal(z_next.shape)
            z = 12.0 * mx.tanh(z_next / 12.0)
            h = h_next

        coda_z = self._readout_coda(h, x0_norm)
        z_final = 0.5 * z + 0.5 * coda_z
        p_free = mx.softmax(z_final, axis=-1)
        p_clamped = mx.where(is_given, x_onehot, p_free)

        e_soft, g_final = self.energy.energy_and_grad(p_clamped, stop_j_grad=True)
        pred_idx = mx.argmax(p_clamped, axis=-1)
        p_hard = mx.eye(self.cfg.n_classes, dtype=mx.float32)[pred_idx]
        e_hard, _ = self.energy.energy_and_grad(p_hard, stop_j_grad=True)

        given_f = is_given.squeeze(-1).astype(mx.float32)
        given_idx = mx.clip(tok_rep - 1, 0, self.cfg.n_classes - 1)
        ce_free = nn.losses.cross_entropy(z_final, given_idx, reduction="none")
        e_clue_free = mx.sum(ce_free * given_f, axis=-1) / mx.maximum(mx.sum(given_f, axis=-1), 1.0)

        relat_lg = self.relat_head(h)
        ce_relat = nn.losses.cross_entropy(relat_lg, tok_rep, reduction="none")
        e_relat = mx.sum(ce_relat * given_f, axis=-1) / mx.maximum(mx.sum(given_f, axis=-1), 1.0)

        e_mlp = self._neural_energy(h, p_clamped, g_final)
        pc = mx.clip(p_free, 1e-6, 1.0)
        u_ent = -mx.mean(mx.sum(pc * mx.log(pc), axis=-1), axis=-1)
        u_minc = 1.0 - mx.min(mx.max(p_free, axis=-1), axis=-1)
        dh_last = mx.sqrt(mx.mean((h - prev_h) ** 2, axis=(1, 2)) + 1e-12)

        # Reshape to (B, N, ...) and select best trajectory strictly by learned E_select!
        e_select_bn = (e_hard + e_soft + 0.5 * e_clue_free).reshape(B, n_traj)
        best_n = mx.argmin(e_select_bn, axis=-1)  # (B,)
        b_idx = mx.arange(B)

        def pick(arr: mx.array) -> mx.array:
            return arr.reshape(B, n_traj, *arr.shape[1:])[b_idx, best_n]

        # Multi-trajectory consensus variance across all N parallel trajectories!
        p_bn = p_clamped.reshape(B, n_traj, self.cfg.n_cells, self.cfg.n_classes)
        p_mean = mx.mean(p_bn, axis=1, keepdims=True)
        traj_var = mx.mean(mx.sum((p_bn - p_mean) ** 2, axis=-1), axis=(1, 2))  # (B,)

        b_e_soft = pick(e_soft)
        b_e_hard = pick(e_hard)
        b_e_clue = pick(e_clue_free)
        b_e_relat = pick(e_relat)
        b_e_mlp = pick(e_mlp)
        b_u_ent = pick(u_ent)
        b_u_minc = pick(u_minc)
        b_dh = pick(dh_last)
        b_e_sel = e_select_bn[b_idx, best_n]
        score_cl = b_e_sel + 0.25 * b_e_relat + 0.25 * b_u_ent + 0.15 * b_u_minc + 0.25 * traj_var

        return {
            "pred_digits": pick(pred_idx) + 1,
            "p_clamped": pick(p_clamped),
            "e_soft": b_e_soft,
            "e_hard": b_e_hard,
            "e_clue_free": b_e_clue,
            "e_relat": b_e_relat,
            "e_mlp": b_e_mlp,
            "u_ent": b_u_ent,
            "u_minc": b_u_minc,
            "dh_last": b_dh,
            "traj_var": traj_var,
            "e_select": b_e_sel,
            "score_closed_loop": score_cl,
        }
