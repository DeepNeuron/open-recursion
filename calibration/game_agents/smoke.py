"""Run the public no-model B0 and a replay from a freshly reset world."""
import hashlib
import json
from pathlib import Path
import sys
from .integrity import check
from .env_adapter import Craftax
from .eval.score import score
from .player import play, Mock

ROOT = Path(__file__).parent


def run(out, pin):
    check(pin)
    out.mkdir(parents=True, exist_ok=False)
    seeds = json.loads((ROOT / "eval/seeds_dev.json").read_text())
    slots = [f"d{i:02}" for i in range(len(seeds))]
    roster = json.dumps(slots).encode()
    (out / "roster.json").write_bytes(roster)
    print("Roster SHA-256", hashlib.sha256(roster).hexdigest(), flush=True)
    env = Craftax()
    ledger = [[slot, "unrun"] for slot in slots]
    path = out / "ledger.json"
    path.write_text(json.dumps(ledger))
    for i, seed in enumerate(seeds):
        check(pin)
        first = play(env, seed)
        (out / f"{slots[i]}.json").write_text(json.dumps(first, ensure_ascii=False))
        result = score(first)
        ledger[i][1] = "failed" if result["failed"] else "reported"
        path.write_text(json.dumps(ledger))
        replay = play(env, seed)
        if first != replay or result["failed"]:
            (out / f"{slots[i]}-replay.json").write_text(json.dumps(replay))
            raise RuntimeError(f"failed B0 or replay mismatch {slots[i]}")
        print(slots[i], first["steps"], "identical replay", result, flush=True)
    mock = play(env, seeds[0], client=Mock())
    (out / "mock.json").write_text(json.dumps(mock, ensure_ascii=False))
    print("mock", mock["steps"], mock["calls"], mock["tokens"], score(mock))
    if score(mock)["failed"]:
        raise RuntimeError("mock failed")


if __name__ == "__main__":
    run(Path(sys.argv[1]), sys.argv[2])
    check(sys.argv[2])
