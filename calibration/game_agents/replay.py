"""Build a portable, read-only dashboard for public development episodes."""
import argparse
import json
import math
from pathlib import Path

from .eval.score import score
from .oracle import Frame, earned
from .qwen.adapter import FrozenQwen, PROFILE_SHA256
from .qwen.demo import demo
from .viewer.preview import preview

ROOT = Path(__file__).resolve().parent
VIEW = ROOT / "viewer"
CLIENTS = {"B0": "Random baseline", "offline-mock-v1": "Scripted mock",
           FrozenQwen.name: "Qwen3-4B adapter · synthetic"}


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def examples():
    wood = load(ROOT / "fixtures/wood.json")
    frames = [e["frame"] for e in wood["events"] if "frame" in e]
    for frame, glyphs in zip(frames, load(VIEW / "wood_glyphs.json"), strict=True):
        frame["glyphs"] = glyphs
    return [wood, demo()]


def summarize(log):
    """Project the original scorer's inputs, never prompts, replies or error details."""
    if type(log["seed"]) is not int or log["seed"] not in load(ROOT / "eval/seeds_dev.json"):
        raise ValueError("public development seeds only")
    if log["client"] not in CLIENTS:
        raise ValueError("unsupported player")
    if log["client"] == FrozenQwen.name:
        info = log.get("adapter", {})
        if info.get("synthetic") is not True or info.get("profile_sha256") != PROFILE_SHA256:
            raise ValueError("unrecognized adapter profile")
    for key in ("calls", "tokens", "steps"):
        n, limit = log[key], log["limits"][key]
        if type(n) is not int or type(limit) is not int or not 0 <= n <= limit:
            raise ValueError("invalid counters")
    if log["cost_usd"] != 0:
        raise ValueError("only zero-cost traces are supported")
    result = score(log)
    actions = load(ROOT / "qwen/demo.json")["actions"]
    frames, first, rewards = [], {}, []
    pending = None
    calls = tokens = errors = 0
    for event in log["events"]:
        if sum(key in event for key in ("action", "frame", "prompt", "response", "error")) != 1:
            raise ValueError("ambiguous event")
        if "action" in event:
            if not frames or pending is not None or event["action"] not in actions:
                raise ValueError("invalid action sequence")
            pending = event["action"]
        elif "frame" in event:
            if frames and pending is None:
                raise ValueError("unpaired frame")
            f = Frame(**event["frame"])
            ids = sorted(earned(f) - first.keys())
            first.update({i: len(frames) for i in ids})
            rewards.append(f.reward)
            frames.append(dict(action=pending or "RESET", glyphs=f.glyphs, delta=f.reward,
                               reward=math.fsum(rewards), floor=f.floor, new=ids,
                               count=len(first), calls=calls, tokens=tokens))
            pending = None
        elif "prompt" in event:
            calls += 1
        elif "response" in event:
            if type(event["tokens"]) is not int or event["tokens"] < 0:
                raise ValueError("invalid usage")
            tokens += event["tokens"]
        else:
            errors += 1
    if (pending is not None and not result["failed"]) or (calls, tokens) != (log["calls"], log["tokens"]):
        raise ValueError("incomplete event accounting")
    return dict(seed=log["seed"], label=CLIENTS[log["client"]], calls=calls, tokens=tokens,
                steps=log["steps"], errors=errors, first=first, frames=frames, score=result)


def render(logs):
    episodes = [summarize(log) for log in logs]
    if not episodes:
        raise ValueError("empty collection")
    names = load(VIEW / "achievements.json")
    payload = json.dumps(dict(episodes=episodes, names=names),
                         allow_nan=False, separators=(",", ":")).replace("<", r"\u003c")
    page = (VIEW / "index.html").read_text(encoding="utf-8")
    for marker, filename in [("/* style */", "style.css"), ("/* script */", "viewer.js")]:
        page = page.replace(marker, (VIEW / filename).read_text(encoding="utf-8"))
    return page.replace("<!-- data -->", payload).replace("<!-- preview -->", preview(episodes, names))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("episodes", nargs="*", type=Path, help="public CRAFTAX-001 log files")
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()
    html = render([load(p) for p in args.episodes] if args.episodes else examples())
    with args.output.open("x", encoding="utf-8") as stream:
        stream.write(html)


if __name__ == "__main__":
    main()
