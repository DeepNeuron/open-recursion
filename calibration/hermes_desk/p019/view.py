"""Build a self-contained viewer for measured council paths and separate thought experiments."""
import argparse
import json
from pathlib import Path

from . import benchmark as b
from .counterexamples import CLOSED, EXPANDED, interpret


def pack(t):
    return dict(after=t["after"], cents=t["cents"], seconds=t["seconds"], gain=t["gain"],
                steps=[[e["peer"], e["choice"], e["outcome"]] for e in t["events"]])


def examples(cases, probes):
    out = []
    for router, case, owner, flip, before, archive in b.scene(cases, probes):
        if router is None:
            continue

        def path(k, schedule):
            return b.trial(router, case, owner, flip, before, k, schedule, archive)

        paths = {k: [pack(path(k, s)) for s in b.SHARED] for k in b.POLICIES if k != "self"}
        # Find the first independent schedule with no verified response for inspection.
        witness = None
        for schedule in b.INDEPENDENT:
            t = path("adaptive", schedule)
            if t["events"][-1]["outcome"] != "verified":
                witness = dict(schedule=schedule, **pack(t))
                break
        out.append(dict(case=case["case"], owner=owner, flip=flip, venue=case["venue"],
                        before=before, key=case["key"], paths=paths, witness=witness))
    return out


def lab():
    initial = dict(resistance="below_resolution")
    cool = dict(**initial, cool_then_field="excluded")
    lab = {"early": {}, "cold": {}, "field": {}}
    for label, models in (("closed", CLOSED), ("expanded", EXPANDED)):
        lab["early"][label] = {"default": interpret(models, initial)}
        lab["cold"][label] = {"default": interpret(models, cool)}
        lab["field"][label] = {k: interpret(models, dict(**cool, field_then_cool=k))
                               for k in ("excluded", "retained")}
        lab["field"][label]["unknown"] = interpret(models, cool, trusted=False)
    return lab


def build(data):
    payload = dict(summary=b.report(data), lab=lab(),
                   examples={p: examples(cases, data["probes"]) for p, cases in data["panels"].items()})
    stars = (b.HERE.parents[2] / "playground/parallax/stars.js").read_text()
    template = (b.HERE / "viewer.html").read_text()
    return template.replace("/* STARS */", stars).replace(
        "/* DATA */null", json.dumps(payload, separators=(",", ":")).replace("<", r"\u003c"))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    page = build(b.replay())
    with args.output.open("x", encoding="utf-8") as handle:
        handle.write(page)
