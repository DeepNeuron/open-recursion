#!/usr/bin/env python3
"""MLX modded-nanogpt (Muon) + Bounded Fixed-Point Looped Core for 9x9 Sudoku (v1.1).

Mirrors `nano_recursion.py` (PRE-NANO-004) with zero domain-specific Sudoku solvers:
- Identical modded-nanogpt primitives: 2D-RoPE (9x9), QK-Norm, ReLU^2, RMSNorm, Muon optimizer.
- Identical Sudoku row/col/box peer attention mask (21 peers per cell) for BOTH Flat and Looped.
- Looped model (~2.50M params, 8.5x smaller than 21.24M Flat) uses Prelude -> Core x K -> Coda
  with Bounded Fixed-Point Recall-Injection + latent-state adaptive early-exit halting.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import mlx.core as mx
import mlx.nn as nn
import numpy as np

from nano_recursion import MuonAdamW, build_2d_rope_cache, apply_2d_rope, count_parameters, rms_norm
from sudoku_data import ROW_IDX, COL_IDX, BOX_IDX


def build_sudoku_peer_mask() -> mx.array:
    """Additive attention mask (1, 1, 81, 81): 0.0 for same row/col/3x3-box peers, -1e9 else."""
    mask = np.full((81, 81), -1e9, dtype=np.float32)
    for i in range(81):
        ri, ci, bi = ROW_IDX[i], COL_IDX[i], BOX_IDX[i]
        for j in range(81):
            if ROW_IDX[j] == ri or COL_IDX[j] == ci or BOX_IDX[j] == bi:
                mask[i, j] = 0.0
    return mx.array(mask)[None, None, :, :]


class SudokuModdedBlock(nn.Module):
    """Pure modded-nanogpt block: Pre-RMSNorm, QK-Norm, 2D-RoPE, Peer Attn, ReLU^2 MLP."""

    def __init__(self, d_model: int, n_heads: int, mlp_mult: int = 4) -> None:
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.head_dim = d_model // n_heads
        self.scale = self.head_dim ** -0.5

        self.qkv = nn.Linear(d_model, 3 * d_model, bias=False)
        self.proj = nn.Linear(d_model, d_model, bias=False)
        self.fc1 = nn.Linear(d_model, mlp_mult * d_model, bias=False)
        self.fc2 = nn.Linear(mlp_mult * d_model, d_model, bias=False)

    def __call__(self, x: mx.array, cos: mx.array, sin: mx.array, attn_mask: mx.array) -> mx.array:
        B, N, D = x.shape
        h = rms_norm(x)
        qkv = self.qkv(h).reshape(B, N, 3, self.n_heads, self.head_dim)
        q = qkv[:, :, 0].transpose(0, 2, 1, 3)
        k = qkv[:, :, 1].transpose(0, 2, 1, 3)
        v = qkv[:, :, 2].transpose(0, 2, 1, 3)

        q = apply_2d_rope(rms_norm(q), cos, sin)
        k = apply_2d_rope(rms_norm(k), cos, sin)

        attn = mx.fast.scaled_dot_product_attention(q, k, v, scale=self.scale, mask=attn_mask)
        attn = attn.transpose(0, 2, 1, 3).reshape(B, N, D)
        x = x + self.proj(attn)

        m = mx.maximum(self.fc1(rms_norm(x)), 0.0)
        x = x + self.fc2(m * m)
        return x


@dataclass
class SudokuFlatConfig:
    vocab_size: int = 10
    grid_size: int = 9
    d_model: int = 384
    n_heads: int = 8
    n_layers: int = 12
    mlp_mult: int = 4


class FlatSudokuNanoGPT(nn.Module):
    """~21.2M Flat 12-layer modded-nanogpt baseline with U-Net skips and Sudoku peer attention."""

    def __init__(self, cfg: SudokuFlatConfig) -> None:
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.d_model)
        self.blocks = [SudokuModdedBlock(cfg.d_model, cfg.n_heads, cfg.mlp_mult) for _ in range(cfg.n_layers)]
        self.skip_weights = mx.zeros((cfg.n_layers,))
        self.head = nn.Linear(cfg.d_model, 9, bias=True)
        self._cos, self._sin = build_2d_rope_cache(cfg.grid_size, cfg.d_model // cfg.n_heads)
        self._mask = build_sudoku_peer_mask()

    def __call__(self, tokens: mx.array) -> mx.array:
        x = self.tok_emb(tokens)
        skips: list[mx.array] = []
        half = len(self.blocks) // 2
        for idx, blk in enumerate(self.blocks):
            if idx < half:
                skips.append(x)
            else:
                x = x + self.skip_weights[idx] * skips[len(self.blocks) - 1 - idx]
            x = blk(x, self._cos, self._sin, self._mask)
        return self.head(rms_norm(x))  # (B, 81, 9)


@dataclass
class SudokuLoopedConfig:
    vocab_size: int = 10
    grid_size: int = 9
    d_model: int = 256
    n_heads: int = 8
    n_prelude: int = 1
    n_core: int = 1
    n_coda: int = 1
    mlp_mult: int = 4


class LoopedSudokuNanoGPT(nn.Module):
    """~2.50M Bounded Fixed-Point Looped modded-nanogpt (8.5x smaller than Flat)."""

    def __init__(self, cfg: SudokuLoopedConfig) -> None:
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.d_model)
        self.prelude = [SudokuModdedBlock(cfg.d_model, cfg.n_heads, cfg.mlp_mult) for _ in range(cfg.n_prelude)]
        self.core = [SudokuModdedBlock(cfg.d_model, cfg.n_heads, cfg.mlp_mult) for _ in range(cfg.n_core)]
        self.coda = [SudokuModdedBlock(cfg.d_model, cfg.n_heads, cfg.mlp_mult) for _ in range(cfg.n_coda)]
        self.recall_proj = nn.Linear(cfg.d_model * 2, cfg.d_model, bias=False)
        self.head = nn.Linear(cfg.d_model, 9, bias=True)
        self._cos, self._sin = build_2d_rope_cache(cfg.grid_size, cfg.d_model // cfg.n_heads)
        self._mask = build_sudoku_peer_mask()

    def _readout(self, h: mx.array) -> mx.array:
        y = h
        for blk in self.coda:
            y = blk(y, self._cos, self._sin, self._mask)
        return self.head(rms_norm(y))  # (B, 81, 9)

    def _step_core(self, h: mx.array, x_in_norm: mx.array) -> mx.array:
        h_norm = rms_norm(h)
        u = h_norm + self.recall_proj(mx.concatenate([h_norm, x_in_norm], axis=-1))
        for blk in self.core:
            u = blk(u, self._cos, self._sin, self._mask)
        return rms_norm(u)

    def __call__(
        self,
        tokens: mx.array,
        n_loops: int = 8,
        warmup_loops: int = 0,
        return_trajectory: bool = False,
        return_fp_loss: bool = False,
    ):
        x_in = self.tok_emb(tokens)
        for blk in self.prelude:
            x_in = blk(x_in, self._cos, self._sin, self._mask)
        x_in_norm = rms_norm(x_in)

        h = x_in_norm
        if warmup_loops > 0:
            for _ in range(warmup_loops):
                h = self._step_core(h, x_in_norm)
            h = mx.stop_gradient(h)

        traj: list[mx.array] = []
        prev_h = h
        for _ in range(n_loops):
            prev_h = h
            h = self._step_core(h, x_in_norm)
            if return_trajectory:
                traj.append(self._readout(h))

        logits = traj[-1] if return_trajectory else self._readout(h)
        if return_fp_loss:
            fp_loss = mx.mean((h - prev_h) ** 2)
            return logits, traj, fp_loss
        if return_trajectory:
            return logits, traj
        return logits

    def forward_adaptive(
        self,
        tokens: mx.array,
        max_loops: int = 48,
        min_loops: int = 6,
        check_every: int = 2,
        dh_threshold: float = 0.08,
    ) -> tuple[mx.array, np.ndarray]:
        """Interactive early-exit halting: check latent rms_norm delta every 2 loops, run Coda once."""
        B = tokens.shape[0]
        x_in = self.tok_emb(tokens)
        for blk in self.prelude:
            x_in = blk(x_in, self._cos, self._sin, self._mask)
        x_in_norm = rms_norm(x_in)

        h = x_in_norm
        active = np.ones(B, dtype=bool)
        halted_h: list[mx.array | None] = [None] * B
        exit_loops = np.full(B, max_loops, dtype=np.int32)

        for k in range(1, max_loops + 1):
            prev_h = h
            h = self._step_core(h, x_in_norm)
            if k >= min_loops and (k % check_every == 0 or k == max_loops):
                dh = mx.sqrt(mx.mean((h - prev_h) ** 2, axis=(1, 2)))
                mx.eval(dh, h)
                dh_np = np.asarray(dh)
                for b in range(B):
                    if active[b] and (dh_np[b] < dh_threshold or k == max_loops):
                        active[b] = False
                        exit_loops[b] = k
                        halted_h[b] = h[b : b + 1]
                if not active.any():
                    break

        final_h = mx.concatenate([hh for hh in halted_h if hh is not None], axis=0)
        logits = self._readout(final_h)
        mx.eval(logits)
        return logits, exit_loops
