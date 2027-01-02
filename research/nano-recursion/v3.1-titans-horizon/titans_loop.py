"""Titans-Loop Core Library: Per-Problem Externalized Fast-Weight Scratchpad (DeltaNet / Titans) in MLX.

Directly tests DeepNeuron/open-recursion AGPI-Zero 011 ("Externalized Intelligence") inside
tiny (~2.5M-2.7M) recursive neural networks:
  - For every input problem, initializes an empty writable associative memory matrix:
      M_0 = 0  of shape (B, H_m, d_k, d_v)   (e.g. 4 x 32 x 32 = 4,096 floats per problem)
  - Reset cleanly to zero between independent problems (zero cross-problem leakage!).
  - At every loop step k = 1..K:
      1. READ:  q_k = L2_norm(W_q h_k);  r_k = W_out(q_k @ M_{k-1})
                h_read = h_k + gate_r(h_k) * r_k   (Memory-as-Gate injection)
      2. WRITE (Exact Delta-Rule / Titans Surprise Step):
                k_k = L2_norm(W_k h_next),  v_k = W_v h_next
                delta_k = v_k - (k_k @ M_{k-1})    (prediction-error / surprise!)
                M_k = beta_k * M_{k-1} + (1 / T) * k_k^T @ (eta_k * delta_k)
                M_k = norm_clip(M_k, max_fro=4.0)  (strictly bounded for K=1..128+!)
  - Exposes `disable_memory=True` for exact causal zero-write ablation on the SAME checkpoint,
    and returns per-problem memory surprise `||delta_k||` as a native PARALLAX epistemic probe!
"""
from __future__ import annotations

import mlx.core as mx
import mlx.nn as nn

from nano_recursion import rms_norm


class TitansFastWeightScratchpad(nn.Module):
    """Lightweight per-problem Delta-rule fast-weight memory (H_m=4, d_k=d_v=32)."""

    def __init__(self, d_model: int, n_heads: int = 4, head_dim: int = 32, max_fro: float = 4.0) -> None:
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.head_dim = head_dim
        self.mem_dim = n_heads * head_dim
        self.max_fro = max_fro

        self.wq = nn.Linear(d_model, self.mem_dim, bias=False)
        self.wk = nn.Linear(d_model, self.mem_dim, bias=False)
        self.wv = nn.Linear(d_model, self.mem_dim, bias=False)
        self.w_out = nn.Linear(self.mem_dim, d_model, bias=False)
        self.w_out.weight = mx.zeros_like(self.w_out.weight)  # smooth zero-init residual

        self.read_gate = nn.Linear(d_model, 1, bias=True)
        self.read_gate.bias = mx.array([0.0], dtype=mx.float32)

        # Learned per-token write learning rate eta in (0, 0.35) and retention beta in (0, 1)
        self.w_eta = nn.Linear(d_model, n_heads, bias=True)
        self.w_eta.bias = mx.full((n_heads,), -0.5)
        self.w_beta = nn.Linear(d_model, n_heads, bias=True)
        self.w_beta.bias = mx.full((n_heads,), 2.0)  # start with high retention (~0.88)

    def init_memory(self, batch_size: int) -> mx.array:
        return mx.zeros((batch_size, self.n_heads, self.head_dim, self.head_dim), dtype=mx.float32)

    def _l2_norm(self, x: mx.array) -> mx.array:
        return x / (mx.sqrt(mx.sum(x * x, axis=-1, keepdims=True) + 1e-6))

    def read(self, h: mx.array, mem: mx.array, disable_memory: bool = False) -> mx.array:
        if disable_memory:
            return h
        B, T, _ = h.shape
        hn = rms_norm(h)
        q = self.wq(hn).reshape(B, T, self.n_heads, self.head_dim).transpose(0, 2, 1, 3)  # (B, H, T, d)
        q = self._l2_norm(q)
        r = (q @ mem).transpose(0, 2, 1, 3).reshape(B, T, self.mem_dim)  # (B, T, H*d)
        g = mx.sigmoid(self.read_gate(hn))  # (B, T, 1)
        return h + g * self.w_out(r)

    def write(
        self, h_next: mx.array, mem: mx.array, disable_memory: bool = False
    ) -> tuple[mx.array, mx.array]:
        """Delta-rule fast-weight write returning (mem_next, surprise_norm (B,))."""
        B, T, _ = h_next.shape
        if disable_memory:
            return mem, mx.zeros((B,), dtype=mx.float32)
        hn = rms_norm(h_next)
        k = self.wk(hn).reshape(B, T, self.n_heads, self.head_dim).transpose(0, 2, 1, 3)  # (B, H, T, d)
        k = self._l2_norm(k)
        v = self.wv(hn).reshape(B, T, self.n_heads, self.head_dim).transpose(0, 2, 1, 3)  # (B, H, T, d)

        # Prediction error / Titans surprise: delta = v - k @ M_{k-1}
        v_pred = k @ mem  # (B, H, T, d)
        delta = v - v_pred
        surprise = mx.sqrt(mx.mean(delta * delta, axis=(1, 2, 3)) + 1e-12)  # (B,)

        eta = 0.35 * mx.sigmoid(self.w_eta(hn)).transpose(0, 2, 1)[:, :, :, None]  # (B, H, T, 1)
        beta = mx.mean(mx.sigmoid(self.w_beta(hn)), axis=1)[:, :, None, None]  # (B, H, 1, 1)

        # Exact normalized Delta-rule update: (1/T) * k^T @ (eta * delta)
        d_mem = (k.transpose(0, 1, 3, 2) @ (eta * delta)) / float(T)  # (B, H, d, d)
        mem_next = beta * mem + d_mem

        # Strict Frobenius norm cap per head so M_k stays rock-solid across K=1..128+
        fro = mx.sqrt(mx.sum(mem_next * mem_next, axis=(2, 3), keepdims=True) + 1e-8)
        scale = mx.minimum(1.0, self.max_fro / fro)
        mem_next = mem_next * scale
        return mem_next, surprise
