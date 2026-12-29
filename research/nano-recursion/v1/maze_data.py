"""Deterministic 15x15 2D Maze generator, exact BFS oracle, and unsolvable control suite.

Every solvable maze is carved as a spanning tree on odd-grid cells, guaranteeing a
100% UNIQUE simple (= shortest) path between any START and GOAL pair.
Zero-trust verifier checks wall integrity, path connectivity, and exact optimality.
"""
from __future__ import annotations

from collections import deque
from dataclasses import dataclass
from pathlib import Path
import json
import numpy as np

# Token vocabulary
WALL = 0
OPEN = 1
START = 2
GOAL = 3

GRID_SIZE = 15  # 15x15 = 225 tokens (7x7 cell lattice with walls between)


def _carve_spanning_tree(rng: np.random.Generator, size: int = GRID_SIZE) -> np.ndarray:
    """Randomized DFS spanning-tree maze on odd coordinates -> unique path between any two open cells."""
    grid = np.zeros((size, size), dtype=np.int32)
    r0 = int(rng.integers(0, size // 2)) * 2 + 1
    c0 = int(rng.integers(0, size // 2)) * 2 + 1
    grid[r0, c0] = OPEN
    stack = [(r0, c0)]
    dirs = [(-2, 0), (2, 0), (0, -2), (0, 2)]

    while stack:
        r, c = stack[-1]
        order = rng.permutation(4)
        carved = False
        for d in order:
            dr, dc = dirs[d]
            nr, nc = r + dr, c + dc
            if 1 <= nr < size - 1 and 1 <= nc < size - 1 and grid[nr, nc] == WALL:
                grid[r + dr // 2, c + dc // 2] = OPEN
                grid[nr, nc] = OPEN
                stack.append((nr, nc))
                carved = True
                break
        if not carved:
            stack.pop()
    return grid


def bfs_shortest_path(grid: np.ndarray, start: tuple[int, int], goal: tuple[int, int]) -> list[tuple[int, int]] | None:
    """Exact BFS shortest path; returns None if unreachable."""
    h, w = grid.shape
    q = deque([start])
    parent: dict[tuple[int, int], tuple[int, int] | None] = {start: None}
    while q:
        r, c = q.popleft()
        if (r, c) == goal:
            path = []
            cur: tuple[int, int] | None = goal
            while cur is not None:
                path.append(cur)
                cur = parent[cur]
            path.reverse()
            return path
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and grid[nr, nc] != WALL and (nr, nc) not in parent:
                parent[(nr, nc)] = (r, c)
                q.append((nr, nc))
    return None


def _all_distances(grid: np.ndarray, start: tuple[int, int]) -> dict[tuple[int, int], int]:
    h, w = grid.shape
    dist = {start: 0}
    q = deque([start])
    while q:
        r, c = q.popleft()
        d = dist[(r, c)]
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nr, nc = r + dr, c + dc
            if 0 <= nr < h and 0 <= nc < w and grid[nr, nc] != WALL and (nr, nc) not in dist:
                dist[(nr, nc)] = d + 1
                q.append((nr, nc))
    return dist


def generate_split(
    num_mazes: int,
    min_len: int,
    max_len: int,
    seed: int,
    size: int = GRID_SIZE,
    block_one_wall: bool = False,
) -> dict[str, np.ndarray]:
    """Generate a deterministic dataset split.

    Returns dict with:
      tokens: (N, size*size) int32 in {0:WALL, 1:OPEN, 2:START, 3:GOAL}
      targets: (N, size*size) float32 in {0.0, 1.0} (all 0.0 if unsolvable)
      lengths: (N,) int32 (shortest path length before blocking; -1 if unsolvable)
      orig_lengths: (N,) int32 (pre-block length)
      solvable: (N,) int32 (1 or 0)
    """
    rng = np.random.default_rng(seed)
    tokens = np.zeros((num_mazes, size * size), dtype=np.int32)
    targets = np.zeros((num_mazes, size * size), dtype=np.float32)
    lengths = np.zeros((num_mazes,), dtype=np.int32)
    orig_lengths = np.zeros((num_mazes,), dtype=np.int32)
    solvable = np.zeros((num_mazes,), dtype=np.int32)

    count = 0
    attempts = 0
    while count < num_mazes:
        attempts += 1
        assert attempts < num_mazes * 200, f"Could not sample length [{min_len},{max_len}]"
        grid = _carve_spanning_tree(rng, size)
        open_cells = list(zip(*np.where(grid == OPEN)))
        # Sample up to 8 start nodes per tree to quickly hit long/short distance ranges
        for _ in range(8):
            start = open_cells[int(rng.integers(0, len(open_cells)))]
            dists = _all_distances(grid, start)
            cands = [cell for cell, d in dists.items() if min_len <= d <= max_len]
            if not cands:
                continue
            goal = cands[int(rng.integers(0, len(cands)))]
            path = bfs_shortest_path(grid, start, goal)
            assert path is not None and len(path) - 1 == dists[goal]

            g_copy = grid.copy()
            g_copy[start] = START
            g_copy[goal] = GOAL

            if block_one_wall:
                # Flip ONE interior cell on the unique path to WALL -> guaranteed disconnected!
                mid_idx = len(path) // 2
                block_cell = path[mid_idx]
                assert block_cell != start and block_cell != goal
                g_copy[block_cell] = WALL
                assert bfs_shortest_path(g_copy, start, goal) is None, "Blocking failed to disconnect"
                tgt = np.zeros((size, size), dtype=np.float32)
                solvable[count] = 0
                lengths[count] = -1
            else:
                tgt = np.zeros((size, size), dtype=np.float32)
                for r, c in path:
                    tgt[r, c] = 1.0
                solvable[count] = 1
                lengths[count] = len(path) - 1

            orig_lengths[count] = len(path) - 1
            tokens[count] = g_copy.reshape(-1)
            targets[count] = tgt.reshape(-1)
            count += 1
            break

    return {
        "tokens": tokens,
        "targets": targets,
        "lengths": lengths,
        "orig_lengths": orig_lengths,
        "solvable": solvable,
    }


def generate_mixed_split(num_mazes: int, seed: int, size: int = GRID_SIZE) -> dict[str, np.ndarray]:
    """70% easy (L in [4, 10]) + 30% hard (L in [20, 42]) for adaptive-halting speed benchmark."""
    n_easy = int(round(num_mazes * 0.7))
    n_hard = num_mazes - n_easy
    d_easy = generate_split(n_easy, 4, 10, seed=seed, size=size)
    d_hard = generate_split(n_hard, 20, 42, seed=seed + 999, size=size)
    rng = np.random.default_rng(seed + 12345)
    perm = rng.permutation(num_mazes)
    return {
        k: np.concatenate([d_easy[k], d_hard[k]], axis=0)[perm]
        for k in d_easy
    }


def verify_predictions_exact(
    tokens: np.ndarray,
    targets: np.ndarray,
    probs: np.ndarray,
    threshold: float = 0.5,
) -> dict[str, float]:
    """Zero-trust exact verifier: checks exact BFS path match, valid connectivity, and zero wall clips."""
    preds = (probs >= threshold).astype(np.int32)
    tgt_bin = (targets >= 0.5).astype(np.int32)
    n = tokens.shape[0]
    size = int(round(np.sqrt(tokens.shape[1])))

    exact_matches = 0
    valid_paths = 0
    wall_clips = 0
    tp = fp = fn = 0

    for i in range(n):
        pred = preds[i]
        tgt = tgt_bin[i]
        tok = tokens[i]

        tp += int(np.sum((pred == 1) & (tgt == 1)))
        fp += int(np.sum((pred == 1) & (tgt == 0)))
        fn += int(np.sum((pred == 0) & (tgt == 1)))

        if np.any((pred == 1) & (tok == WALL)):
            wall_clips += 1

        if np.array_equal(pred, tgt):
            exact_matches += 1
            valid_paths += 1
        else:
            # Check if predicted open cells at least contain a valid path from START to GOAL with no walls
            grid_tok = tok.reshape(size, size)
            grid_pred = pred.reshape(size, size)
            starts = list(zip(*np.where(grid_tok == START)))
            goals = list(zip(*np.where(grid_tok == GOAL)))
            if starts and goals and not np.any((grid_pred == 1) & (grid_tok == WALL)):
                s_pos, g_pos = starts[0], goals[0]
                if grid_pred[s_pos] == 1 and grid_pred[g_pos] == 1:
                    # BFS restricted strictly to predicted=1 cells
                    restricted = np.where(grid_pred == 1, OPEN, WALL)
                    if bfs_shortest_path(restricted, s_pos, g_pos) is not None:
                        valid_paths += 1

    f1 = (2 * tp) / max(1, 2 * tp + fp + fn)
    return {
        "n": n,
        "exact_maze_acc": exact_matches / max(1, n),
        "valid_path_acc": valid_paths / max(1, n),
        "wall_clip_rate": wall_clips / max(1, n),
        "cell_f1": f1,
    }


def compute_auroc(scores: np.ndarray, labels: np.ndarray) -> float:
    """Exact Mann-Whitney U AUROC (labels=1 for positive/impossible class)."""
    scores = np.asarray(scores, dtype=float)
    labels = np.asarray(labels, dtype=int)
    pos = scores[labels == 1]
    neg = scores[labels == 0]
    if len(pos) == 0 or len(neg) == 0:
        return 0.5
    # Vectorized pairwise comparison with 0.5 credit for exact ties
    diff = pos[:, None] - neg[None, :]
    wins = float(np.sum(diff > 0)) + 0.5 * float(np.sum(diff == 0))
    return wins / float(len(pos) * len(neg))
