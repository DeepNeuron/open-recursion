"""Rank only declared development goals. Break ties in declared order."""
import json
from pathlib import Path
from .oracle import success

ROOT = Path(__file__).parent
PROTOCOL = json.loads((ROOT / "eval/protocol.json").read_text())
TASKS = tuple(PROTOCOL["development_tasks"])
TRANSFER = tuple(PROTOCOL["transfer_tasks"])
if set(TASKS).intersection(TRANSFER):
    raise ValueError("overlapping tasks")


def choose(frame, failed_attempts, *, fixed=False):
    todo = [t for t in TASKS if not success(frame, t)]
    if not todo:
        return None
    return todo[0] if fixed else min(todo, key=lambda t: failed_attempts.get(t, 0))
