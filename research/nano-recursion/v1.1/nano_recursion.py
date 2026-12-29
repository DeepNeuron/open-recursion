"""MLX modded-nanogpt + Muon Optimizer + Prelude-Core-Coda Looped Recursion.

Authentic modded-nanogpt primitives:
- 2D Rotary Position Embeddings (2D-RoPE on row & col)
- QK-Norm (RMSNorm on Q & K)
- ReLU^2 MLP
- Parameter-free RMSNorm
- U-Net / Input-injection residual skip across recursion loops
- Muon optimizer (5-step Newton-Schulz orthogonalization on 2D hidden matrices + AdamW on 1D/embeddings)
- Adaptive early-exit halting + per-loop epistemic revision delta (Delta-KL / max-delta-p)
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import mlx.core as mx
import mlx.nn as nn
import mlx.utils as mx_utils
import numpy as np


def rms_norm(x: mx.array, eps: float = 1e-6) -> mx.array:
    return x * mx.rsqrt(mx.mean(x * x, axis=-1, keepdims=True) + eps)


def build_2d_rope_cache(grid_size: int, head_dim: int, base: float = 100.0) -> tuple[mx.array, mx.array]:
    """Precompute 2D-RoPE (cos, sin) for a grid_size x grid_size lattice.

    Splits head_dim in half: first half rotates by row, second half rotates by col.
    """
    assert head_dim % 4 == 0, "head_dim must be divisible by 4 for 2D-RoPE"
    quarter = head_dim // 4
    inv_freq = 1.0 / (base ** (mx.arange(0, quarter, dtype=mx.float32) / quarter))

    coords = mx.arange(grid_size, dtype=mx.float32)
    rows = mx.repeat(coords, grid_size)          # (N,)
    cols = mx.tile(coords, (grid_size,))         # (N,)

    ang_r = rows[:, None] * inv_freq[None, :]    # (N, quarter)
    ang_c = cols[:, None] * inv_freq[None, :]    # (N, quarter)
    ang = mx.concatenate([ang_r, ang_c], axis=-1)  # (N, head_dim // 2)
    return mx.cos(ang), mx.sin(ang)


def apply_2d_rope(x: mx.array, cos: mx.array, sin: mx.array) -> mx.array:
    """Apply 2D-RoPE to x of shape (B, H, N, D)."""
    x1 = x[..., 0::2]
    x2 = x[..., 1::2]
    c = cos[None, None, :, :]
    s = sin[None, None, :, :]
    out1 = x1 * c - x2 * s
    out2 = x1 * s + x2 * c
    return mx.stack([out1, out2], axis=-1).reshape(x.shape)


def build_local_window_mask(grid_size: int, radius: int = 2) -> mx.array:
    """Additive attention mask (0 inside (2*radius+1)^2 spatial window, -1e9 outside)."""
    coords = [(r, c) for r in range(grid_size) for c in range(grid_size)]
    n = len(coords)
    mask = np.full((n, n), -1e9, dtype=np.float32)
    for i, (r1, c1) in enumerate(coords):
        for j, (r2, c2) in enumerate(coords):
            if max(abs(r1 - r2), abs(c1 - c2)) <= radius:
                mask[i, j] = 0.0
    return mx.array(mask)[None, None, :, :]  # (1, 1, N, N)


class ModdedBlock(nn.Module):
    """Single modded-nanogpt Transformer block: QK-Norm + 2D-RoPE + 3x3 local grid mix + ReLU^2 MLP."""

    def __init__(self, d_model: int, n_heads: int, grid_size: int = 15, mlp_mult: int = 4) -> None:
        super().__init__()
        assert d_model % n_heads == 0
        self.d_model = d_model
        self.n_heads = n_heads
        self.grid_size = grid_size
        self.head_dim = d_model // n_heads
        self.scale = 1.0 / math.sqrt(self.head_dim)

        self.qkv = nn.Linear(d_model, 3 * d_model, bias=False)
        self.proj = nn.Linear(d_model, d_model, bias=False)
        self.dwconv = nn.Conv2d(d_model, d_model, kernel_size=3, padding=1, groups=d_model, bias=False)
        self.fc1 = nn.Linear(d_model, mlp_mult * d_model, bias=False)
        self.fc2 = nn.Linear(mlp_mult * d_model, d_model, bias=False)

    def __call__(self, x: mx.array, cos: mx.array, sin: mx.array, attn_mask: mx.array | None = None) -> mx.array:
        B, N, D = x.shape
        G = self.grid_size
        h = rms_norm(x)
        qkv = self.qkv(h).reshape(B, N, 3, self.n_heads, self.head_dim)
        q = qkv[:, :, 0].transpose(0, 2, 1, 3)  # (B, H, N, Dh)
        k = qkv[:, :, 1].transpose(0, 2, 1, 3)
        v = qkv[:, :, 2].transpose(0, 2, 1, 3)

        # modded-nanogpt QK-Norm + 2D-RoPE
        q = apply_2d_rope(rms_norm(q), cos, sin)
        k = apply_2d_rope(rms_norm(k), cos, sin)

        attn = mx.fast.scaled_dot_product_attention(q, k, v, scale=self.scale, mask=attn_mask)
        attn = attn.transpose(0, 2, 1, 3).reshape(B, N, D)
        local = self.dwconv(h.reshape(B, G, G, D)).reshape(B, N, D)
        x = x + self.proj(attn + local)

        # modded-nanogpt ReLU^2 MLP
        m = mx.maximum(self.fc1(rms_norm(x)), 0.0)
        x = x + self.fc2(m * m)
        return x


@dataclass
class NanoConfig:
    arch: str = "looped"          # "flat" or "looped"
    vocab_size: int = 4
    grid_size: int = 15
    d_model: int = 256
    n_heads: int = 8
    n_layers: int = 8             # used when arch == "flat"
    n_prelude: int = 1            # used when arch == "looped"
    n_core: int = 2               # weight-tied core blocks looped K times
    n_coda: int = 1               # output projection block
    mlp_mult: int = 4
    window_radius: int = 0        # 0 = global attention; >0 = local (2r+1)x(2r+1) window attention


class NanoRecursionModel(nn.Module):
    """Unified Flat vs Prelude-Core-Coda Looped modded-nanogpt."""

    def __init__(self, cfg: NanoConfig) -> None:
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.d_model)
        self.head = nn.Linear(cfg.d_model, 1, bias=True)

        if cfg.arch == "flat":
            self.blocks = [ModdedBlock(cfg.d_model, cfg.n_heads, cfg.grid_size, cfg.mlp_mult) for _ in range(cfg.n_layers)]
            # U-Net skip gates for flat modded-nanogpt
            self.skip_weights = mx.zeros((cfg.n_layers,))
        elif cfg.arch == "looped":
            self.prelude = [ModdedBlock(cfg.d_model, cfg.n_heads, cfg.grid_size, cfg.mlp_mult) for _ in range(cfg.n_prelude)]
            self.core = [ModdedBlock(cfg.d_model, cfg.n_heads, cfg.grid_size, cfg.mlp_mult) for _ in range(cfg.n_core)]
            self.coda = [ModdedBlock(cfg.d_model, cfg.n_heads, cfg.grid_size, cfg.mlp_mult) for _ in range(cfg.n_coda)]
            # Strictly bounded Recall-Injection: fuses rms_norm(h) + rms_norm(x_in) into O(1)-norm state at every loop
            self.recall_proj = nn.Linear(cfg.d_model * 2, cfg.d_model, bias=False)
        else:
            raise ValueError(f"Unknown arch: {cfg.arch}")

        self._cos, self._sin = build_2d_rope_cache(cfg.grid_size, cfg.d_model // cfg.n_heads)
        self._mask = build_local_window_mask(cfg.grid_size, cfg.window_radius) if cfg.window_radius > 0 else None

    def _readout(self, h: mx.array) -> mx.array:
        for blk in self.coda:
            h = blk(h, self._cos, self._sin, self._mask)
        return self.head(rms_norm(h)).squeeze(-1)  # (B, N)

    def _step_core(self, h: mx.array, x_in_norm: mx.array) -> mx.array:
        """One strictly bounded fixed-point recursion step: O(1) norm invariant across K=1..128."""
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
        return_fp_diff: bool = False,
    ) -> Any:
        x0 = self.tok_emb(tokens)  # (B, N, D)

        if self.cfg.arch == "flat":
            h = x0
            skips: list[mx.array] = []
            half = len(self.blocks) // 2
            for idx, blk in enumerate(self.blocks):
                if idx < half:
                    skips.append(h)
                else:
                    mirror = skips[len(self.blocks) - 1 - idx]
                    h = h + self.skip_weights[idx] * mirror
                h = blk(h, self._cos, self._sin, self._mask)
            logits = self.head(rms_norm(h)).squeeze(-1)
            return (logits, [logits]) if return_trajectory else logits

        # Prelude-Core-Coda Looped modded-nanogpt with strictly bounded fixed-point Recall-Injection
        x_in = x0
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
        if return_fp_diff:
            fp_loss = mx.mean((h - prev_h) * (h - prev_h))
            return logits, traj, fp_loss
        return (logits, traj) if return_trajectory else logits

    def forward_adaptive(
        self,
        tokens: mx.array,
        max_loops: int = 32,
        min_loops: int = 4,
        halt_delta_h: float = 0.08,
        check_every: int = 2,
    ) -> tuple[mx.array, mx.array, mx.array]:
        """Fast latent-state adaptive early-exit inference (runs Coda ONCE at exit, zero wasted readout!)."""
        assert self.cfg.arch == "looped"
        B = tokens.shape[0]
        x_in = self.tok_emb(tokens)
        for blk in self.prelude:
            x_in = blk(x_in, self._cos, self._sin, self._mask)
        x_in_norm = rms_norm(x_in)

        h = x_in_norm
        prev_h = h
        done = mx.zeros((B,), dtype=mx.bool_)
        loops_used = mx.full((B,), max_loops, dtype=mx.int32)
        saved_h = mx.zeros_like(h)
        final_dh = mx.ones((B,), dtype=mx.float32)

        for step in range(1, max_loops + 1):
            h = self._step_core(h, x_in_norm)

            if step >= min_loops and (step % check_every == 0 or step == max_loops):
                dh = mx.sqrt(mx.mean((h - prev_h) * (h - prev_h), axis=(1, 2)))
                newly_done = (~done) & (dh < halt_delta_h)
                if step == max_loops:
                    newly_done = ~done

                saved_h = mx.where(newly_done[:, None, None], h, saved_h)
                loops_used = mx.where(newly_done, mx.full((B,), step, dtype=mx.int32), loops_used)
                final_dh = mx.where(newly_done, dh, final_dh)
                done = done | newly_done
                prev_h = h

                mx.eval(done)
                if bool(mx.all(done).item()):
                    break

        final_logits = self._readout(saved_h)
        return final_logits, loops_used, final_dh


def count_parameters(model: nn.Module) -> int:
    return sum(v.size for _, v in mx_utils.tree_flatten(model.parameters()))


def newton_schulz_5(G: mx.array, steps: int = 5, eps: float = 1e-7) -> mx.array:
    """Keller Jordan's modded-nanogpt 5-step Newton-Schulz orthogonalization for Muon."""
    a, b, c = 3.4445, -4.7750, 2.0315
    X = G.astype(mx.float32)
    transposed = False
    if X.shape[0] > X.shape[1]:
        X = X.T
        transposed = True
    norm = mx.sqrt(mx.sum(X * X)) + eps
    X = X / norm
    for _ in range(steps):
        A = X @ X.T
        B = b * A + c * (A @ A)
        X = a * X + B @ X
    if transposed:
        X = X.T
    return X


class MuonAdamW:
    """Hybrid Muon (for 2D hidden weight matrices) + AdamW (for embeddings, heads, 1D params)."""

    def __init__(
        self,
        muon_lr: float = 0.02,
        adam_lr: float = 1e-3,
        momentum: float = 0.95,
        weight_decay: float = 0.01,
        betas: tuple[float, float] = (0.9, 0.95),
        eps: float = 1e-8,
    ) -> None:
        self.muon_lr = muon_lr
        self.adam_lr = adam_lr
        self.momentum = momentum
        self.weight_decay = weight_decay
        self.b1, self.b2 = betas
        self.eps = eps
        self.step_num = 0
        self.state: dict[str, dict[str, mx.array]] = {}

    def _is_muon_param(self, name: str, arr: mx.array) -> bool:
        if arr.ndim != 2:
            return False
        if "tok_emb" in name or "head" in name:
            return False
        return True

    def update(self, model: nn.Module, grads: dict[str, Any], lr_scale: float = 1.0) -> None:
        self.step_num += 1
        flat_params = dict(mx_utils.tree_flatten(model.parameters()))
        flat_grads = dict(mx_utils.tree_flatten(grads))
        updated: list[tuple[str, mx.array]] = []

        bc1 = 1.0 - (self.b1 ** self.step_num)
        bc2 = 1.0 - (self.b2 ** self.step_num)

        for name, p in flat_params.items():
            g = flat_grads.get(name)
            if g is None:
                updated.append((name, p))
                continue
            st = self.state.setdefault(name, {})

            if self._is_muon_param(name, p):
                buf = st.get("buf")
                if buf is None:
                    buf = mx.zeros_like(g)
                buf = self.momentum * buf + g
                st["buf"] = buf
                # Nesterov lookahead + Newton-Schulz orthogonalization
                g_nesterov = g + self.momentum * buf
                orth = newton_schulz_5(g_nesterov, steps=5)
                # Aspect-ratio scaling from modded-nanogpt
                scale = max(1.0, p.shape[0] / p.shape[1]) ** 0.5
                lr = self.muon_lr * lr_scale * scale
                p_new = p * (1.0 - lr * self.weight_decay) - lr * orth
            else:
                m = st.get("m")
                v = st.get("v")
                if m is None:
                    m = mx.zeros_like(g)
                    v = mx.zeros_like(g)
                m = self.b1 * m + (1.0 - self.b1) * g
                v = self.b2 * v + (1.0 - self.b2) * (g * g)
                st["m"] = m
                st["v"] = v
                m_hat = m / bc1
                v_hat = v / bc2
                lr = self.adam_lr * lr_scale
                p_new = p * (1.0 - lr * self.weight_decay) - lr * (m_hat / (mx.sqrt(v_hat) + self.eps))

            updated.append((name, p_new))

        model.update(mx_utils.tree_unflatten(updated))
