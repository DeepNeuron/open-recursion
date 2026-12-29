#!/usr/bin/env python3
"""Deterministic 9x9 Sudoku generator, exact bitmask solver, and exact verifier.

Produces:
- Solvable unique-solution 9x9 Sudokus across clue-count difficulty tiers:
  - Train / ID: 32-44 clues (disjoint base boards between train and eval!)
  - OOD-Hard:   22-28 clues (deep constraint-propagation chains, harder than train!)
- Zero-shot hidden-contradiction impossible Sudokus:
  - Every given clue is locally valid (no duplicate in any row, col, or 3x3 box),
    yet the exact bitmask solver verifies ZERO valid global solutions!
"""
from __future__ import annotations

import pathlib
import time
import numpy as np

# Precompute peer indices for each of the 81 cells
PEERS: list[list[int]] = []
ROW_IDX = [i // 9 for i in range(81)]
COL_IDX = [i % 9 for i in range(81)]
BOX_IDX = [(i // 27) * 3 + (i % 9) // 3 for i in range(81)]

for _i in range(81):
    _r, _c, _b = ROW_IDX[_i], COL_IDX[_i], BOX_IDX[_i]
    _p = [
        _j for _j in range(81)
        if _j != _i and (ROW_IDX[_j] == _r or COL_IDX[_j] == _c or BOX_IDX[_j] == _b)
    ]
    PEERS.append(_p)

ALL_MASK = 0x1FF  # 9 bits for digits 1..9
BIT_TO_DIGIT = {1 << d: d + 1 for d in range(9)}


def count_solutions(board: list[int], limit: int = 2) -> int:
    """Fast exact bitmask MRV Sudoku solver returning number of solutions up to `limit`."""
    row_m = [0] * 9
    col_m = [0] * 9
    box_m = [0] * 9
    empties: list[int] = []

    for i, v in enumerate(board):
        if v:
            bit = 1 << (v - 1)
            r, c, b = ROW_IDX[i], COL_IDX[i], BOX_IDX[i]
            if (row_m[r] & bit) or (col_m[c] & bit) or (box_m[b] & bit):
                return 0
            row_m[r] |= bit
            col_m[c] |= bit
            box_m[b] |= bit
        else:
            empties.append(i)

    found = 0

    def dfs(rem: list[int]) -> None:
        nonlocal found
        if found >= limit:
            return
        if not rem:
            found += 1
            return

        # Choose empty cell with minimum remaining values (MRV)
        best_idx = -1
        best_cand = 0
        best_cnt = 10
        for k, cell in enumerate(rem):
            used = row_m[ROW_IDX[cell]] | col_m[COL_IDX[cell]] | box_m[BOX_IDX[cell]]
            cand = ALL_MASK ^ used
            if cand == 0:
                return
            cnt = cand.bit_count()
            if cnt < best_cnt:
                best_cnt = cnt
                best_cand = cand
                best_idx = k
                if cnt == 1:
                    break

        cell = rem[best_idx]
        nxt = rem[:best_idx] + rem[best_idx + 1 :]
        r, c, b = ROW_IDX[cell], COL_IDX[cell], BOX_IDX[cell]
        cand = best_cand
        while cand:
            bit = cand & -cand
            cand ^= bit
            row_m[r] |= bit
            col_m[c] |= bit
            box_m[b] |= bit
            dfs(nxt)
            row_m[r] ^= bit
            col_m[c] ^= bit
            box_m[b] ^= bit
            if found >= limit:
                return

    dfs(empties)
    return found


def generate_solved_board(rng: np.random.Generator) -> list[int]:
    """Generate a random valid complete 9x9 Sudoku grid via randomized bitmask backtracking."""
    row_m = [0] * 9
    col_m = [0] * 9
    box_m = [0] * 9
    board = [0] * 81

    def fill(pos: int) -> bool:
        if pos == 81:
            return True
        r, c, b = ROW_IDX[pos], COL_IDX[pos], BOX_IDX[pos]
        cand = ALL_MASK ^ (row_m[r] | col_m[c] | box_m[b])
        if not cand:
            return False
        bits = []
        while cand:
            bit = cand & -cand
            cand ^= bit
            bits.append(bit)
        if len(bits) > 1:
            rng.shuffle(bits)
        for bit in bits:
            board[pos] = BIT_TO_DIGIT[bit]
            row_m[r] |= bit
            col_m[c] |= bit
            box_m[b] |= bit
            if fill(pos + 1):
                return True
            row_m[r] ^= bit
            col_m[c] ^= bit
            box_m[b] ^= bit
            board[pos] = 0
        return False

    fill(0)
    return board


def carve_unique_puzzle(
    solved: list[int],
    min_clues: int,
    max_clues: int,
    rng: np.random.Generator,
) -> list[int] | None:
    """Remove clues from a solved board while strictly maintaining a unique solution."""
    target = int(rng.integers(min_clues, max_clues + 1))
    puzzle = list(solved)
    order = rng.permutation(81).tolist()
    clues = 81

    for pos in order:
        if clues <= target:
            break
        saved = puzzle[pos]
        puzzle[pos] = 0
        if count_solutions(puzzle, limit=2) != 1:
            puzzle[pos] = saved
        else:
            clues -= 1

    if min_clues <= clues <= max_clues:
        return puzzle
    return None


def random_symmetry(puzzle: np.ndarray, solution: np.ndarray, rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray]:
    """Apply a random exact Sudoku symmetry-group transform (preserves uniqueness & difficulty)."""
    p = puzzle.reshape(9, 9).copy()
    s = solution.reshape(9, 9).copy()

    # Random band & row-within-band permutations
    bands = rng.permutation(3)
    row_perm = np.concatenate([b * 3 + rng.permutation(3) for b in bands])
    stacks = rng.permutation(3)
    col_perm = np.concatenate([st * 3 + rng.permutation(3) for st in stacks])
    p = p[row_perm][:, col_perm]
    s = s[row_perm][:, col_perm]

    if rng.random() < 0.5:
        p = p.T
        s = s.T

    # Random digit relabeling (0 stays 0)
    dmap = np.zeros(10, dtype=np.int32)
    dmap[1:] = rng.permutation(np.arange(1, 10, dtype=np.int32))
    return dmap[p].reshape(81), dmap[s].reshape(81)


def generate_base_puzzles(
    n_base: int,
    min_clues: int,
    max_clues: int,
    seed: int,
) -> tuple[np.ndarray, np.ndarray]:
    """Generate `n_base` completely independent unique-solution Sudokus."""
    rng = np.random.default_rng(seed)
    puzzles, solutions = [], []
    attempts = 0
    while len(puzzles) < n_base:
        attempts += 1
        sol = generate_solved_board(rng)
        puz = carve_unique_puzzle(sol, min_clues, max_clues, rng)
        if puz is not None:
            puzzles.append(puz)
            solutions.append(sol)
    return np.asarray(puzzles, dtype=np.int32), np.asarray(solutions, dtype=np.int32)


def expand_with_symmetries(
    base_puz: np.ndarray,
    base_sol: np.ndarray,
    n_total: int,
    seed: int,
) -> dict[str, np.ndarray]:
    """Expand base puzzles via exact Sudoku symmetries for training."""
    rng = np.random.default_rng(seed)
    n_base = len(base_puz)
    puzzles = np.empty((n_total, 81), dtype=np.int32)
    solutions = np.empty((n_total, 81), dtype=np.int32)
    clues = np.empty(n_total, dtype=np.int32)
    for i in range(n_total):
        b = i % n_base
        if i < n_base:
            p, s = base_puz[b], base_sol[b]
        else:
            p, s = random_symmetry(base_puz[b], base_sol[b], rng)
        puzzles[i] = p
        solutions[i] = s
        clues[i] = int((p > 0).sum())
    # Shuffle deterministically
    perm = rng.permutation(n_total)
    return {
        "puzzles": puzzles[perm],
        "solutions": solutions[perm],
        "clues": clues[perm],
    }


def make_hidden_contradiction_split(
    solvable_puzzles: np.ndarray,
    solvable_solutions: np.ndarray,
    seed: int,
) -> dict[str, np.ndarray]:
    """Create subtly IMPOSSIBLE Sudokus with ZERO local conflicts and ZERO global solutions!

    Takes each unseen solvable puzzle, picks an empty cell, and inserts a wrong digit that
    does NOT conflict with any existing clue in its row, column, or 3x3 box — then verifies
    with the exact bitmask solver that the resulting puzzle has 0 global solutions!
    """
    rng = np.random.default_rng(seed)
    n = len(solvable_puzzles)
    imp_puz = np.empty((n, 81), dtype=np.int32)
    corrupt_pos = np.empty(n, dtype=np.int32)

    for idx in range(n):
        base = solvable_puzzles[idx].tolist()
        sol = solvable_solutions[idx].tolist()
        empties = [i for i in range(81) if base[i] == 0]
        rng.shuffle(empties)
        done = False
        for pos in empties:
            peer_vals = {base[j] for j in PEERS[pos] if base[j] > 0}
            candidates = [d for d in range(1, 10) if d != sol[pos] and d not in peer_vals]
            if not candidates:
                continue
            rng.shuffle(candidates)
            for d in candidates:
                cand_board = list(base)
                cand_board[pos] = d
                if count_solutions(cand_board, limit=1) == 0:
                    imp_puz[idx] = cand_board
                    corrupt_pos[idx] = pos
                    done = True
                    break
            if done:
                break
        if not done:
            # Fallback: change an existing clue to a locally legal but globally impossible digit
            clue_cells = [i for i in range(81) if base[i] > 0]
            rng.shuffle(clue_cells)
            for pos in clue_cells:
                peer_vals = {base[j] for j in PEERS[pos] if base[j] > 0}
                for d in range(1, 10):
                    if d != base[pos] and d not in peer_vals:
                        cand_board = list(base)
                        cand_board[pos] = d
                        if count_solutions(cand_board, limit=1) == 0:
                            imp_puz[idx] = cand_board
                            corrupt_pos[idx] = pos
                            done = True
                            break
                if done:
                    break
        assert done, f"Failed to construct hidden-contradiction Sudoku for idx={idx}"

    return {"puzzles": imp_puz, "corrupt_pos": corrupt_pos}


def verify_sudoku_exact(
    puzzles: np.ndarray,
    solutions: np.ndarray,
    pred_digits: np.ndarray,
) -> dict[str, float]:
    """Deterministic exact Sudoku constraint & solution verifier.

    Args:
        puzzles:     (N, 81) int in [0..9] (0 = blank)
        solutions:   (N, 81) int in [1..9]
        pred_digits: (N, 81) int in [1..9] (model's argmax + 1)
    """
    n = len(puzzles)
    exact_board = 0
    valid_board = 0
    clue_ok = 0
    total_violations = 0
    blank_correct = 0
    blank_total = 0

    full_set = {1, 2, 3, 4, 5, 6, 7, 8, 9}
    for i in range(n):
        puz = puzzles[i]
        sol = solutions[i]
        pred = pred_digits[i]

        clue_mask = puz > 0
        blank_mask = ~clue_mask
        c_ok = bool(np.all(pred[clue_mask] == puz[clue_mask]))
        if c_ok:
            clue_ok += 1

        blank_correct += int((pred[blank_mask] == sol[blank_mask]).sum())
        blank_total += int(blank_mask.sum())

        grid = pred.reshape(9, 9)
        viol = 0
        for r in range(9):
            if len(set(grid[r].tolist())) != 9:
                viol += 9 - len(set(grid[r].tolist()))
        for c in range(9):
            if len(set(grid[:, c].tolist())) != 9:
                viol += 9 - len(set(grid[:, c].tolist()))
        for br in range(0, 9, 3):
            for bc in range(0, 9, 3):
                box = grid[br : br + 3, bc : bc + 3].reshape(-1).tolist()
                if len(set(box)) != 9:
                    viol += 9 - len(set(box))
        total_violations += viol

        if c_ok and viol == 0:
            valid_board += 1
        if bool(np.array_equal(pred, sol)):
            exact_board += 1

    return {
        "n": int(n),
        "exact_board_acc": round(exact_board / n, 4),
        "valid_board_acc": round(valid_board / n, 4),
        "clue_preserved_acc": round(clue_ok / n, 4),
        "blank_cell_acc": round(blank_correct / max(1, blank_total), 4),
        "mean_violations": round(total_violations / n, 3),
    }


def load_or_build_sudoku_splits(cache_path: str | pathlib.Path = "runs/sudoku_splits_v1.npz") -> dict[str, dict[str, np.ndarray]]:
    """Build or load cached deterministic Sudoku train/eval splits with zero overlap."""
    path = pathlib.Path(cache_path)
    if path.exists():
        d = np.load(path)
        return {
            "train": {"puzzles": d["train_puz"], "solutions": d["train_sol"], "clues": d["train_clues"]},
            "id": {"puzzles": d["id_puz"], "solutions": d["id_sol"], "clues": d["id_clues"]},
            "ood_hard": {"puzzles": d["ood_puz"], "solutions": d["ood_sol"], "clues": d["ood_clues"]},
            "mixed": {"puzzles": d["mix_puz"], "solutions": d["mix_sol"], "clues": d["mix_clues"]},
            "imp_id": {"puzzles": d["imp_id_puz"], "corrupt_pos": d["imp_id_pos"]},
            "imp_ood": {"puzzles": d["imp_ood_puz"], "corrupt_pos": d["imp_ood_pos"]},
        }

    t0 = time.perf_counter()
    print("[sudoku_data] Generating independent base unique-solution Sudokus...")
    # 1,500 independent base train puzzles (32-44 clues) -> expanded to 24,000 via exact Sudoku symmetries
    tr_base_p, tr_base_s = generate_base_puzzles(1500, 32, 44, seed=5101)
    train_sp = expand_with_symmetries(tr_base_p, tr_base_s, 24000, seed=5102)
    print(f"  train: 24,000 puzzles (clues {train_sp['clues'].min()}..{train_sp['clues'].max()}) in {time.perf_counter()-t0:.1f}s")

    # Completely independent disjoint evaluation splits (separate RNG seeds, no symmetry expansion!)
    id_p, id_s = generate_base_puzzles(500, 32, 42, seed=6201)
    id_sp = {"puzzles": id_p, "solutions": id_s, "clues": (id_p > 0).sum(axis=1).astype(np.int32)}
    print(f"  id: 500 puzzles (clues {id_sp['clues'].min()}..{id_sp['clues'].max()}) in {time.perf_counter()-t0:.1f}s")

    ood_p, ood_s = generate_base_puzzles(500, 22, 28, seed=6202)
    ood_sp = {"puzzles": ood_p, "solutions": ood_s, "clues": (ood_p > 0).sum(axis=1).astype(np.int32)}
    print(f"  ood_hard: 500 puzzles (clues {ood_sp['clues'].min()}..{ood_sp['clues'].max()}, mean={ood_sp['clues'].mean():.1f}) in {time.perf_counter()-t0:.1f}s")

    # Mixed split (300 ID + 200 OOD-Hard from separate seeds)
    m_id_p, m_id_s = generate_base_puzzles(300, 32, 42, seed=6203)
    m_ood_p, m_ood_s = generate_base_puzzles(200, 22, 28, seed=6204)
    mix_p = np.concatenate([m_id_p, m_ood_p], axis=0)
    mix_s = np.concatenate([m_id_s, m_ood_s], axis=0)
    rng_m = np.random.default_rng(6205)
    perm_m = rng_m.permutation(len(mix_p))
    mix_sp = {"puzzles": mix_p[perm_m], "solutions": mix_s[perm_m], "clues": (mix_p[perm_m] > 0).sum(axis=1).astype(np.int32)}

    # Hidden-contradiction impossible splits (0 local conflicts, 0 global solutions!)
    imp_id_sp = make_hidden_contradiction_split(id_p, id_s, seed=7301)
    imp_ood_sp = make_hidden_contradiction_split(ood_p, ood_s, seed=7302)
    print(f"  imp_id & imp_ood: 500 + 500 hidden-contradiction puzzles verified 0-solution in {time.perf_counter()-t0:.1f}s")

    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(
        path,
        train_puz=train_sp["puzzles"], train_sol=train_sp["solutions"], train_clues=train_sp["clues"],
        id_puz=id_sp["puzzles"], id_sol=id_sp["solutions"], id_clues=id_sp["clues"],
        ood_puz=ood_sp["puzzles"], ood_sol=ood_sp["solutions"], ood_clues=ood_sp["clues"],
        mix_puz=mix_sp["puzzles"], mix_sol=mix_sp["solutions"], mix_clues=mix_sp["clues"],
        imp_id_puz=imp_id_sp["puzzles"], imp_id_pos=imp_id_sp["corrupt_pos"],
        imp_ood_puz=imp_ood_sp["puzzles"], imp_ood_pos=imp_ood_sp["corrupt_pos"],
    )
    return {
        "train": train_sp, "id": id_sp, "ood_hard": ood_sp,
        "mixed": mix_sp, "imp_id": imp_id_sp, "imp_ood": imp_ood_sp,
    }


if __name__ == "__main__":
    splits = load_or_build_sudoku_splits()
    for k, v in splits.items():
        print(f"Split {k:10s}: shape={v['puzzles'].shape}")
