"""Compare with an externally pinned inventory digest, never reseal automatically."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check(pin, root=ROOT):
    manifest = root / "fixtures/inventory.json"
    if digest(manifest) != pin:
        raise ValueError("unrecognized inventory")
    entries = json.loads(manifest.read_bytes())
    if not entries:
        raise ValueError("empty inventory")
    for name, expected in entries.items():
        path = root / name
        if path.resolve() != path or digest(path) != expected:
            raise ValueError(f"hash drift: {name}")
    if digest(root / "eval/protocol.json") != (root / "fixtures/protocol.sha256").read_text().strip():
        raise ValueError("bad protocol pin")


def fixture_source(item):
    path = ROOT / "skill_library/skills" / (item["id"] + ".py")
    if (item["status"] != "test-only" or path.resolve().parent != ROOT / "skill_library/skills"
            or digest(path) != item["sha256"]):
        raise ValueError("unknown or modified fixture")
    return path.read_text()
