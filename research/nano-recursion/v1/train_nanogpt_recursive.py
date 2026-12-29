#!/usr/bin/env python3
"""Drop-in single-file PyTorch implementation of Nano-Recursion (modded-nanogpt + Muon + Looped Core).

Mirrors the verified Apple Silicon MLX architecture (`nano_recursion.py` / PRE-NANO-004)
so CUDA / Linux / PyTorch nanoGPT users can run the exact same Flat vs. Bounded Fixed-Point
Looped modded-nanogpt experiment out of the box.

Usage:
    python train_nanogpt_recursive.py --arch looped --steps 1200 --device auto
    python train_nanogpt_recursive.py --arch flat   --steps 1200 --device auto
"""
from __future__ import annotations

import argparse
import math
import time
from dataclasses import dataclass

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

from maze_data import generate_split, verify_predictions_exact


def rms_norm(x: torch.Tensor, eps: float = 1e-6) -> torch.Tensor:
    return x * torch.rsqrt(x.pow(2).mean(dim=-1, keepdim=True) + eps)


def build_2d_rope_cache(grid_size: int, head_dim: int, device: torch.device, base: float = 100.0):
    assert head_dim % 4 == 0
    q = head_dim // 4
    inv_freq = 1.0 / (base ** (torch.arange(0, q, device=device, dtype=torch.float32) / q))
    coords = torch.arange(grid_size, device=device, dtype=torch.float32)
    rows = coords.repeat_interleave(grid_size)
    cols = coords.repeat(grid_size)
    ang = torch.cat([rows[:, None] * inv_freq[None, :], cols[:, None] * inv_freq[None, :]], dim=-1)
    return torch.cos(ang), torch.sin(ang)


def apply_2d_rope(x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor) -> torch.Tensor:
    x1, x2 = x[..., 0::2], x[..., 1::2]
    c, s = cos[None, None, :, :], sin[None, None, :, :]
    return torch.stack([x1 * c - x2 * s, x1 * s + x2 * c], dim=-1).flatten(-2)


def build_local_window_mask(grid_size: int, radius: int, device: torch.device) -> torch.Tensor:
    coords = [(r, c) for r in range(grid_size) for c in range(grid_size)]
    n = len(coords)
    mask = torch.full((n, n), float("-inf"), device=device)
    for i, (r1, c1) in enumerate(coords):
        for j, (r2, c2) in enumerate(coords):
            if max(abs(r1 - r2), abs(c1 - c2)) <= radius:
                mask[i, j] = 0.0
    return mask[None, None, :, :]


class ModdedBlock(nn.Module):
    """modded-nanogpt block: QK-Norm + 2D-RoPE + 3x3 local grid mix + ReLU^2 MLP."""

    def __init__(self, d_model: int, n_heads: int, grid_size: int = 15, mlp_mult: int = 4) -> None:
        super().__init__()
        self.d_model = d_model
        self.n_heads = n_heads
        self.grid_size = grid_size
        self.head_dim = d_model // n_heads
        self.qkv = nn.Linear(d_model, 3 * d_model, bias=False)
        self.proj = nn.Linear(d_model, d_model, bias=False)
        self.dwconv = nn.Conv2d(d_model, d_model, kernel_size=3, padding=1, groups=d_model, bias=False)
        self.fc1 = nn.Linear(d_model, mlp_mult * d_model, bias=False)
        self.fc2 = nn.Linear(mlp_mult * d_model, d_model, bias=False)

    def forward(self, x: torch.Tensor, cos: torch.Tensor, sin: torch.Tensor, mask: torch.Tensor | None = None) -> torch.Tensor:
        B, N, D = x.shape
        G = self.grid_size
        h = rms_norm(x)
        q, k, v = self.qkv(h).reshape(B, N, 3, self.n_heads, self.head_dim).unbind(dim=2)
        q = apply_2d_rope(rms_norm(q.transpose(1, 2)), cos, sin)
        k = apply_2d_rope(rms_norm(k.transpose(1, 2)), cos, sin)
        v = v.transpose(1, 2)
        attn = F.scaled_dot_product_attention(q, k, v, attn_mask=mask).transpose(1, 2).reshape(B, N, D)
        local = self.dwconv(h.transpose(1, 2).reshape(B, D, G, G)).reshape(B, D, N).transpose(1, 2)
        x = x + self.proj(attn + local)
        m = F.relu(self.fc1(rms_norm(x)))
        x = x + self.fc2(m * m)
        return x


@dataclass
class RecursiveGPTConfig:
    arch: str = "looped"
    vocab_size: int = 4
    grid_size: int = 15
    d_model: int = 256
    n_heads: int = 8
    n_layers: int = 12
    n_prelude: int = 1
    n_core: int = 1
    n_coda: int = 1
    window_radius: int = 1


class RecursiveNanoGPT(nn.Module):
    def __init__(self, cfg: RecursiveGPTConfig, device: torch.device) -> None:
        super().__init__()
        self.cfg = cfg
        self.tok_emb = nn.Embedding(cfg.vocab_size, cfg.d_model)
        self.head = nn.Linear(cfg.d_model, 1, bias=True)
        if cfg.arch == "flat":
            self.blocks = nn.ModuleList([ModdedBlock(cfg.d_model, cfg.n_heads, cfg.grid_size) for _ in range(cfg.n_layers)])
            self.skip_weights = nn.Parameter(torch.zeros(cfg.n_layers))
        else:
            self.prelude = nn.ModuleList([ModdedBlock(cfg.d_model, cfg.n_heads, cfg.grid_size) for _ in range(cfg.n_prelude)])
            self.core = nn.ModuleList([ModdedBlock(cfg.d_model, cfg.n_heads, cfg.grid_size) for _ in range(cfg.n_core)])
            self.coda = nn.ModuleList([ModdedBlock(cfg.d_model, cfg.n_heads, cfg.grid_size) for _ in range(cfg.n_coda)])
            self.recall_proj = nn.Linear(cfg.d_model * 2, cfg.d_model, bias=False)

        cos, sin = build_2d_rope_cache(cfg.grid_size, cfg.d_model // cfg.n_heads, device)
        self.register_buffer("cos", cos)
        self.register_buffer("sin", sin)
        mask = build_local_window_mask(cfg.grid_size, cfg.window_radius, device) if cfg.window_radius > 0 else None
        self.register_buffer("attn_mask", mask)

    def _readout(self, h: torch.Tensor) -> torch.Tensor:
        for blk in self.coda:
            h = blk(h, self.cos, self.sin, self.attn_mask)
        return self.head(rms_norm(h)).squeeze(-1)

    def _step_core(self, h: torch.Tensor, x_in_norm: torch.Tensor) -> torch.Tensor:
        hn = rms_norm(h)
        u = hn + self.recall_proj(torch.cat([hn, x_in_norm], dim=-1))
        for blk in self.core:
            u = blk(u, self.cos, self.sin, self.attn_mask)
        return rms_norm(u)

    def forward(self, tokens: torch.Tensor, n_loops: int = 8, warmup_loops: int = 0, return_traj: bool = False):
        x0 = self.tok_emb(tokens)
        if self.cfg.arch == "flat":
            h, skips = x0, []
            half = len(self.blocks) // 2
            for idx, blk in enumerate(self.blocks):
                if idx < half:
                    skips.append(h)
                else:
                    h = h + self.skip_weights[idx] * skips[len(self.blocks) - 1 - idx]
                h = blk(h, self.cos, self.sin, self.attn_mask)
            logits = self.head(rms_norm(h)).squeeze(-1)
            return (logits, [logits], torch.tensor(0.0, device=x0.device)) if return_traj else logits

        x_in = x0
        for blk in self.prelude:
            x_in = blk(x_in, self.cos, self.sin, self.attn_mask)
        x_in_norm = rms_norm(x_in)

        h = x_in_norm
        if warmup_loops > 0:
            with torch.no_grad():
                for _ in range(warmup_loops):
                    h = self._step_core(h, x_in_norm)
            h = h.detach()

        traj, prev_h = [], h
        for _ in range(n_loops):
            prev_h = h
            h = self._step_core(h, x_in_norm)
            if return_traj:
                traj.append(self._readout(h))
        logits = traj[-1] if return_traj else self._readout(h)
        fp_loss = F.mse_loss(h, prev_h)
        return (logits, traj, fp_loss) if return_traj else logits


@torch.no_grad()
def newton_schulz_5(G: torch.Tensor, steps: int = 5, eps: float = 1e-7) -> torch.Tensor:
    a, b, c = 3.4445, -4.7750, 2.0315
    X = G.float()
    transposed = X.shape[0] > X.shape[1]
    if transposed:
        X = X.T
    X = X / (X.norm() + eps)
    for _ in range(steps):
        A = X @ X.T
        X = a * X + (b * A + c * (A @ A)) @ X
    return X.T if transposed else X


class Muon(torch.optim.Optimizer):
    """Keller Jordan modded-nanogpt Muon optimizer for 2D hidden weight matrices."""

    def __init__(self, params, lr: float = 0.02, momentum: float = 0.95, weight_decay: float = 0.01):
        super().__init__(params, dict(lr=lr, momentum=momentum, weight_decay=weight_decay))

    @torch.no_grad()
    def step(self):
        for group in self.param_groups:
            lr, mu, wd = group["lr"], group["momentum"], group["weight_decay"]
            for p in group["params"]:
                if p.grad is None:
                    continue
                st = self.state[p]
                buf = st.setdefault("buf", torch.zeros_like(p.grad))
                buf.mul_(mu).add_(p.grad)
                g_nes = p.grad + mu * buf
                orth = newton_schulz_5(g_nes)
                scale = max(1.0, p.shape[0] / p.shape[1]) ** 0.5
                p.mul_(1.0 - lr * scale * wd).add_(orth.to(p.dtype), alpha=-lr * scale)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--arch", choices=["flat", "looped"], default="looped")
    ap.add_argument("--steps", type=int, default=1200)
    ap.add_argument("--batch-size", type=int, default=64)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--device", default="auto")
    args = ap.parse_args()

    torch.manual_seed(args.seed)
    rng = np.random.default_rng(args.seed)
    dev = torch.device(
        ("cuda" if torch.cuda.is_available() else "mps" if torch.backends.mps.is_available() else "cpu")
        if args.device == "auto" else args.device
    )

    cfg = (
        RecursiveGPTConfig(arch="flat", d_model=384, n_heads=8, n_layers=12, window_radius=1)
        if args.arch == "flat"
        else RecursiveGPTConfig(arch="looped", d_model=256, n_heads=8, n_prelude=1, n_core=1, n_coda=1, window_radius=1)
    )
    model = RecursiveNanoGPT(cfg, dev).to(dev)
    n_params = sum(p.numel() for p in model.parameters())
    print(f"[PyTorch] arch={cfg.arch} | params={n_params:,} | device={dev}")

    muon_params = [p for n, p in model.named_parameters() if p.ndim == 2 and "tok_emb" not in n and "head" not in n]
    adam_params = [p for n, p in model.named_parameters() if not (p.ndim == 2 and "tok_emb" not in n and "head" not in n)]
    opt_muon = Muon(muon_params, lr=0.02, weight_decay=0.01)
    opt_adam = torch.optim.AdamW(adam_params, lr=1.5e-3, betas=(0.9, 0.95), weight_decay=0.01)

    train_d = generate_split(12000, 6, 16, seed=1001)
    id_d = generate_split(500, 6, 16, seed=2001)
    ood_d = generate_split(500, 18, 28, seed=2002)

    t0 = time.perf_counter()
    pos_w = torch.tensor(3.0, device=dev)
    warmup = max(20, int(0.05 * args.steps))
    for step in range(1, args.steps + 1):
        if step <= warmup:
            lr_mult = step / warmup
        else:
            progress = (step - warmup) / max(1, args.steps - warmup)
            lr_mult = 0.05 + 0.95 * 0.5 * (1.0 + math.cos(math.pi * progress))
        opt_muon.param_groups[0]["lr"] = 0.02 * lr_mult
        opt_adam.param_groups[0]["lr"] = 1.5e-3 * lr_mult

        idx = rng.integers(0, len(train_d["tokens"]), size=args.batch_size)
        xb = torch.tensor(train_d["tokens"][idx], dtype=torch.long, device=dev)
        yb = torch.tensor(train_d["targets"][idx], dtype=torch.float32, device=dev)

        opt_muon.zero_grad(set_to_none=True)
        opt_adam.zero_grad(set_to_none=True)
        if cfg.arch == "flat":
            loss = F.binary_cross_entropy_with_logits(model(xb), yb, pos_weight=pos_w)
        else:
            wk = int(rng.integers(4, 19))
            _, traj, fp = model(xb, n_loops=5, warmup_loops=wk, return_traj=True)
            loss = (
                0.55 * F.binary_cross_entropy_with_logits(traj[-1], yb, pos_weight=pos_w)
                + 0.30 * F.binary_cross_entropy_with_logits(traj[-2], yb, pos_weight=pos_w)
                + 0.15 * F.binary_cross_entropy_with_logits(traj[-3], yb, pos_weight=pos_w)
                + 0.05 * fp
            )
        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
        opt_muon.step()
        opt_adam.step()
        if step in (1, 100, 300, 600, 1000, args.steps):
            print(f"  step {step:4d}/{args.steps} | loss={loss.item():.4f} | {time.perf_counter() - t0:.1f}s")

    model.eval()
    with torch.no_grad():
        for name, sp in [("ID (L<=16)", id_d), ("OOD-Med (L=18..28)", ood_d)]:
            ks = [1] if cfg.arch == "flat" else [8, 16, 32, 48, 64]
            for k in ks:
                chunks = []
                for start in range(0, len(sp["tokens"]), 64):
                    xb = torch.tensor(sp["tokens"][start : start + 64], dtype=torch.long, device=dev)
                    chunks.append(torch.sigmoid(model(xb, n_loops=k)).cpu().numpy())
                probs = np.concatenate(chunks, axis=0)
                m = verify_predictions_exact(sp["tokens"], sp["targets"], probs)
                print(f"  {name:18s} K={k:2d} | exact={m['exact_maze_acc']*100:5.1f}% | wall_clips={m['wall_clip_rate']*100:.1f}%")


if __name__ == "__main__":
    main()
