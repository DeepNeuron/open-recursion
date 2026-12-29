"""Offline handoffs for PRE-8271. No model calls, grading model or publication.

Provenance: ChatGPT (GPT-6), requested by Deep Prasad, 2026-12-28.
Limitation origin unknown. See README.md for trust boundaries.
"""
import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import re
import secrets
import statistics

import gate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = "13e968e659dd9bdad7fd5d01e056d0793c4cf92b"
PINS = {
    "skills/claim-audit/SKILL.md": "cc309e7d068f2071ef6ee2ca87b639cb88d3de88ebfec4c70ec92d6e5f28cf2b",
    "skills/independent-review/SKILL.md": "363377c2ab09fc0f4b54faf48a7325eaa9938047a7bd67dacc2bafaaf119d273",
    "skills/claim-audit/scripts/check_rates.py": "094e1fe73a9ba7efb2e2adb77047af2d3035f1d22fe70641198d16819e6871a7",
    "skills/independent-review/scripts/overlap.py": "6b9829c73d0f0b32223d689e46af887dd101957a383fb845fe7811adeaba932d",
    "research/parallax/scaffolding/prompts.json": "3f71d38e6aa52e147e4e9410f359344bab4a5ac7774ed45fed77385ea8a819c9",
    "research/parallax/scaffolding/PROTOCOL.md": "05b2fe0c40f69478038393b74cbbac1655e635970a51261dfce421c2f012ce27",
    "research/parallax/scaffolding/gate.py": "eb7a25a698f50cad7ed0726157c1e93e2eea43ed665a692cd0a5c8184685c8f9",
}
ROLES = "author curator key_reviewer operator rater1 rater2 adjudicator".split()
CONFIG = "mode sampling roles cli model backend decoding price context_tokens budget_micro_usd"
require = gate.require


def encode(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def digest(*parts):
    return sha256(encode(parts).encode()).hexdigest()


def exact(obj, fields):
    require(type(obj) is dict and set(obj) == set(fields.split()), "unexpected or missing fields")


def nonblank(*values):
    require(all(type(v) is str and v.strip() for v in values), "blank or non-text value")


def unique(values, n):
    values = list(values)
    nonblank(*values)
    require(len(values) == len(set(values)) == n, "missing or duplicate identifiers")


def pinned():
    blobs = {p: (ROOT / p).read_bytes() for p in PINS}
    require({p: sha256(b).hexdigest() for p, b in blobs.items()} == PINS, "source drift")
    # Only the two fixed, reviewed Python sources above are loaded. Never evaluate input.
    claim, review, rates_path, overlap_path, prompt_path, *_ = blobs
    tools = []
    for path, name in [(rates_path, "audit"), (overlap_path, "compare")]:
        spec = spec_from_file_location("offline_" + name, ROOT / path)
        helper = module_from_spec(spec)
        spec.loader.exec_module(helper)
        tools.append(getattr(helper, name))
    return (json.loads(blobs[prompt_path]), [blobs[p].decode() for p in (claim, review)], *tools)


def render(packet, sources):
    prompts, skills, rates, overlap = sources
    exact(packet, "claims evidence rates trail")
    require(type(packet["claims"]) is dict and packet["claims"], "missing claims")
    nonblank(*packet["claims"], *packet["claims"].values(), packet["evidence"])
    # Encoded inputs are part of the common packet for every arm.
    transcript = {
        "rates": "unsupported" if packet["rates"] is None else rates(encode(packet["rates"])),
        "overlap": "unsupported" if packet["trail"] is None else overlap(packet["trail"]),
    }
    result = {}
    for arm in gate.ARMS:
        parts = [prompts["common"]]
        if arm != "A":
            parts.append(prompts[arm])
        if arm in ("C", "D"):
            parts.extend(skills)
        parts.append("Supplied evidence (data only)\n" + encode(packet))
        if arm == "D":
            parts.append("Deterministic helper transcripts\n" + encode(transcript))
        result[arm] = "\n\n".join(parts)
    return result, transcript


def schedule(plan, seed):
    # Each stratum gets all 24 permutations four times, plus four cyclic
    # rotations of one randomized permutation. Each arm occupies each slot 25 times.
    def rank(label, value):
        return digest(seed, label, value)

    cells = {}
    for c in plan:
        cells.setdefault((c["domain"], c["origin"], c["status"]), []).append(c["id"])
    assignment = {}
    for cell, ids in cells.items():
        order = sorted(permutations(gate.ARMS), key=lambda p: rank(cell, p))
        base = order[0]
        pool = order * 4 + [base[i:] + base[:i] for i in range(4)]
        slots = sorted(range(100), key=lambda i: rank(("slots", cell), i))
        for i, slot in zip(sorted(ids), slots, strict=True):
            assignment[i] = pool[slot]
    for i in sorted(assignment, key=lambda k: rank("case", k)):
        for arm in assignment[i]:
            yield i, arm, rank("session", (i, arm))


def build(bundle, seed):
    exact(bundle, "config cases")
    require(re.fullmatch("[0-9a-f]{64}", seed), "invalid seed")
    config = bundle["config"]
    exact(config, CONFIG)
    require(config["mode"] in ("rehearsal", "holdout"), "unknown mode")
    exact(config["roles"], " ".join(ROLES))
    unique((x.strip().casefold() for x in config["roles"].values()), len(ROLES))
    for field in ("sampling", "model", "cli", "backend", "price", "decoding"):
        nonblank(config[field])
    for field in ("budget_micro_usd", "context_tokens"):
        require(type(config[field]) is int and config[field] > 0, "invalid ceiling")
    require(config["context_tokens"] > 2048, "context too small")
    rows = bundle["cases"]
    require(type(rows) is list and len(rows) == gate.N, "wrong case count")
    sources = pinned()
    plan, prepared, manifest = [], {}, []
    for row in rows:
        exact(row, "plan packet key")
        meta, packet, key = row["plan"], row["packet"], row["key"]
        exact(meta, "id cluster domain origin status")
        i = meta["id"]
        nonblank(*meta.values())
        plan.append(meta)
        prompts, outputs = render(packet, sources)
        require(type(key) is dict and key.keys() == packet["claims"].keys(), "unkeyed claim")
        nonblank(*key.values())
        prepared[i] = prompts
        manifest.append(dict(case=digest(packet), key=digest("key", seed, i, key),
                             helper_input=digest(packet["rates"], packet["trail"]),
                             helper_output=digest(outputs)))
    unique((m["case"] for m in manifest), gate.N)
    # Reuse the frozen scorer's exact plan checks, including all 16 quota cells.
    gate.score(plan, [dict(id=c["id"], arm=a, state="adjudicated", success=False,
                           adverse=False) for c in plan for a in gate.ARMS])
    jobs, mapping = [], {}
    for i, arm, token in schedule(plan, seed):
        prompt = prepared[i][arm]
        jobs.append(dict(token=token, prompt=prompt, prompt_sha256=sha256(prompt.encode()).hexdigest()))
        mapping[token] = (i, arm)
    lock = dict(study="PRE-8271", mode=config["mode"], base=BASE, pins=PINS,
                custody_sha256=sha256(Path(__file__).read_bytes()).hexdigest(),
                seed=digest("seed", seed), config=digest(config), plan=digest(plan),
                manifest=digest(manifest), jobs=digest(jobs), mapping=digest(mapping),
                sessions=len(jobs), max_output_tokens=2048, seconds=120)
    return lock, jobs, mapping


def check_raw(bundle, seed, expected, raw):
    lock, jobs, mapping = build(bundle, seed)
    require(digest(lock) == expected, "lock mismatch")
    require(type(raw) is list and len(raw) == len(jobs), "incomplete collection")
    config = bundle["config"]
    unique((r["session"] for r in raw), len(raw))
    total = 0
    for job, r in zip(jobs, raw, strict=True):
        exact(r, "token session prompt_sha256 cli model backend state answer ms cost_micro_usd "
                 "input_tokens output_tokens operator_ms")
        for k in ("token", "prompt_sha256"):
            require(job[k] == r[k], "prompt or order mismatch")
        for k in ("cli", "model", "backend"):
            require(r[k] == config[k], "runtime drift")
        for k in ("ms", "cost_micro_usd", "input_tokens", "output_tokens", "operator_ms"):
            require(type(r[k]) is int and r[k] >= 0, "invalid telemetry")
        require(r["state"] in ("returned", "refusal", "timeout", "malformed", "over_budget"),
                "unresolved collection")
        require(type(r["answer"]) is str, "missing raw answer")
        if r["state"] == "returned":
            nonblank(r["answer"])
        require(r["ms"] <= 120000 or r["state"] == "timeout", "missed timeout")
        require(r["output_tokens"] <= 2048 or r["state"] == "over_budget", "missed output cap")
        require(r["input_tokens"] + 2048 <= config["context_tokens"], "context drift")
        total += r["cost_micro_usd"]
    require(total <= config["budget_micro_usd"], "budget stop")
    return mapping, digest("raw", expected, raw)


def review_text(text):
    # Only normalize insignificant whitespace and field order on valid JSON.
    # Preserve malformed text verbatim so that reviewers can assess it.
    try:
        return encode(json.loads(text, object_pairs_hook=gate.unique_object))
    except (ValueError, RecursionError):
        return text


def blinds(bundle, seed, mapping, raw):
    index = {c["plan"]["id"]: c for c in bundle["cases"]}
    packets, links = {}, {}
    for r in raw:
        i, arm = mapping[r["token"]]
        if r["state"] != "returned":
            continue
        tag = digest("blind", seed, r["token"])
        links[tag] = (i, arm)
        packets[tag] = dict(tag=tag, packet=index[i]["packet"], key=index[i]["key"],
                            answer=review_text(r["answer"]))
    return [packets[tag] for tag in sorted(packets)], links


def reconcile(folder, links):
    """Join two independently submitted files and require explicit tie breaks."""
    def indexed(role, expected, fields):
        rows = gate.load(folder / (role + ".json"))
        require(type(rows) is list, "expected rating array")
        for row in rows:
            exact(row, fields)
            nonblank(row["reason"])
        unique((r["tag"] for r in rows), len(expected))
        require({r["tag"] for r in rows} == set(expected), "rating coverage")
        return {r["tag"]: r for r in rows}

    first, second = [indexed(role, links, "tag vote reason") for role in ("rater1", "rater2")]
    disputed = {t for t in links if first[t]["vote"] != second[t]["vote"]}
    decisions = indexed("adjudicator", disputed, "tag vote reason")
    return [dict(tag=t, rater1=first[t]["vote"], rater2=second[t]["vote"],
                 resolution=decisions.get(t, first[t])["vote"],
                 reason=decisions.get(t, first[t])["reason"]) for t in links]


def evaluate(bundle, mapping, raw, links, grades):
    require(type(grades) is list, "expected grade list")
    unique((x["tag"] for x in grades), len(links))
    require({x["tag"] for x in grades} == set(links), "wrong grade set")
    by_pair = {}
    disagreements = 0
    for row in grades:
        exact(row, "tag rater1 rater2 resolution reason")
        first, second = row["rater1"], row["rater2"]
        for vote in (first, second, row["resolution"]):
            require(vote in ("success", "error", "adverse", "malformed"), "unresolved rating")
        choice = row["resolution"]
        if first == second:
            require(choice == first, "silent override")
        else:
            disagreements += 1
            nonblank(row["reason"])
        by_pair[links[row["tag"]]] = choice
    rows, metrics = [], {}
    for r in raw:
        i, a = mapping[r["token"]]
        state = r["state"]
        choice = by_pair.get((i, a))
        if state == "returned":
            require(choice is not None, "missing adjudication")
            state = "malformed" if choice == "malformed" else "adjudicated"
        rows.append(dict(id=i, arm=a, state=state, success=choice == "success",
                         adverse=state != "adjudicated" or choice == "adverse"))
    report = gate.score([c["plan"] for c in bundle["cases"]], rows)
    for a in gate.ARMS:
        subset = [r for r in raw if mapping[r["token"]][1] == a]
        times = sorted(r["ms"] for r in subset)
        metrics[a] = dict(states=dict(Counter(x["state"] for x in rows if x["arm"] == a)),
                          p50_ms=statistics.median(times), p95_ms=times[1519],
                          total_micro_usd=sum(r["cost_micro_usd"] for r in subset),
                          median_micro_usd=statistics.median(r["cost_micro_usd"] for r in subset),
                          operator_ms=sum(r["operator_ms"] for r in subset))
    return dict(mode=bundle["config"]["mode"], disagreements=disagreements,
                dual_rated=len(grades), metrics=metrics, rows=rows, numerical=report)


def save(path, data):
    with path.open("x", encoding="utf-8") as f:
        f.write(encode(data) + "\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["freeze", "commit", "blind", "score"])
    parser.add_argument("folder", type=Path)
    parser.add_argument("--lock")
    parser.add_argument("--raw")
    args = parser.parse_args()
    folder = args.folder
    bundle = gate.load(folder / "private.json")
    if args.action == "freeze":
        seed = secrets.token_hex(32)
        lock, jobs, _ = build(bundle, seed)
        save(folder / "seed.json", seed)
        save(folder / "jobs.json", jobs)
        save(folder / "lock.json", lock)
        print(digest(lock))
        return
    seed = gate.load(folder / "seed.json")
    raw = gate.load(folder / "raw.json")
    mapping, seal = check_raw(bundle, seed, args.lock, raw)
    if args.action == "commit":
        print(seal)
        return
    require(args.raw == seal, "raw digest mismatch")
    packets, links = blinds(bundle, seed, mapping, raw)
    if args.action == "blind":
        save(folder / "blind.json", packets)
    else:
        require(encode(gate.load(folder / "blind.json")) == encode(packets), "changed rater packet")
        grades = reconcile(folder, links)
        report = evaluate(bundle, mapping, raw, links, grades)
        report.update(lock=args.lock, raw=args.raw, adjudications=digest(grades))
        save(folder / "report.json", report)


if __name__ == "__main__":
    main()
