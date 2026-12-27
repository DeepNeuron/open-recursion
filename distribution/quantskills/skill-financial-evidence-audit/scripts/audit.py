# SPDX-License-Identifier: GPL-3.0-only
"""Audit supplied records for a single claim, or inspect TradingAgents JSONL locally."""
import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), "duplicate JSON key")
    return obj


def invalid(_):
    raise ValueError("invalid JSON number")


def load(text):
    return json.loads(text, object_pairs_hook=unique, parse_constant=invalid)


def stamp(s):
    require(isinstance(s, str) and re.fullmatch(
        r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d(?:\.\d{1,6})?(?:Z|[+-](?:[01]\d|2[0-3]):[0-5]\d)", s)
        and not s.endswith("-00:00"), "expected timestamp with known UTC offset")
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00")).astimezone(timezone.utc)
    except (OverflowError, ValueError):
        raise ValueError("invalid calendar time") from None


def ident(value):
    require(isinstance(value, str) and re.fullmatch(r"[a-zA-Z0-9_][a-zA-Z0-9_.:-]{0,159}", value),
            "invalid or empty identifier")
    return value


def check_fields(obj, required, optional=()):
    require(isinstance(obj, dict) and set(required) <= set(obj)
            and set(obj) <= set(required) | set(optional), "missing or unrecognized field")


def audit(data):
    check_fields(data, ["claim_id", "as_of", "max_age_seconds", "min_origins", "records"])
    claim = ident(data["claim_id"])
    cutoff = stamp(data["as_of"])
    age, target = data["max_age_seconds"], data["min_origins"]
    require(type(age) is int and age >= 0 and type(target) is int and target > 0, "invalid policy")
    require(isinstance(data["records"], list), "expected a list of records")
    seen, reasons, by_origin, aliases = set(), {}, defaultdict(list), defaultdict(set)
    for row in data["records"]:
        check_fields(row, ["id", "origin", "observed_at", "available_at", "status", "stance"], ["source_key"])
        rid = ident(row["id"])
        require(rid not in seen, "duplicate record id")
        seen.add(rid)
        origin = row["origin"]
        if origin is not None:
            ident(origin)
        key = row.get("source_key")
        if key is not None:
            ident(key)
        status, stance = row["status"], row["stance"]
        require(status in ("valid", "withdrawn", "unknown", "cached"), "invalid record status")
        require(stance in ("supports", "opposes", "unknown"), "invalid stance")
        obs = stamp(row["observed_at"]) if row["observed_at"] is not None else None
        avail = stamp(row["available_at"]) if row["available_at"] is not None else None
        flags = []
        if obs is None or avail is None:
            flags.append("missing_time")
        if obs and obs > cutoff:
            flags.append("future_observation")
        if avail and avail > cutoff:
            flags.append("unavailable_at_cutoff")
        if obs and avail and obs > avail:
            flags.append("inverted_time")
        if obs and (cutoff - obs).total_seconds() > age:
            flags.append("stale")
        if status != "valid":
            flags.append(status if status != "unknown" else "status_unknown")
        if origin is None:
            flags.append("origin_unknown")
        if stance == "unknown":
            flags.append("stance_unknown")
        if flags:
            reasons[rid] = flags
            continue
        by_origin[origin].append((rid, stance))
        if key:
            aliases[key].add(origin)
    collisions = {k: sorted(v) for k, v in aliases.items() if len(v) > 1}
    contested = {x for group in collisions.values() for x in group}
    groups, supporting, opposing, unresolved = {}, [], [], []
    for origin, rows in sorted(by_origin.items()):
        sides = {v for _, v in rows}
        verdict = "conflict" if len(sides) > 1 else next(iter(sides))
        if origin in contested or verdict == "conflict":
            unresolved.append(origin)
        elif verdict == "supports":
            supporting.append(origin)
        else:
            opposing.append(origin)
        groups[origin] = {"ids": sorted(r for r, _ in rows), "stance": verdict,
                          "shared_key_dispute": origin in contested}
    state = ("review_conflict" if unresolved or opposing else
             "threshold_met" if len(supporting) >= target else "insufficient")
    return {"claim_id": claim, "as_of": cutoff.isoformat(), "max_age_seconds": age,
            "min_origins": target, "records": len(seen), "eligible_rows": len(seen)-len(reasons),
            "excluded": reasons, "origins": groups, "source_key_collisions": collisions,
            "supporting_origins": supporting, "opposing_origins": opposing,
            "unresolved_origins": unresolved, "support_gap": max(0, target-len(supporting)),
            "result": state, "independence_verified": False}


def inspect_events(lines, as_of):
    """Inventory article metadata without inferring claim support or historical availability."""
    cutoff = stamp(as_of)
    rows, urls, articles, seen, missing = [], defaultdict(list), defaultdict(list), set(), []
    pages, calls = 0, {}
    for lineno, line in enumerate(lines, 1):
        if not line.strip():
            continue
        packet = load(line)
        require(isinstance(packet, dict) and isinstance(packet.get("event"), dict), "expected event envelope")
        e = packet["event"]
        if e.get("type") not in ("tool.called", "tool.completed"):
            continue
        session = ident(packet.get("session"))
        call = ident(e.get("call"))
        key = (session, packet.get("run"), packet.get("turn"), call)
        if e["type"] == "tool.called":
            calls[key] = e.get("name")
            continue
        if "articleSources" not in e:
            if calls.get(key) == "news":
                missing.append(lineno)
            continue
        require(calls.get(key, "news") == "news", "unexpected article metadata on non-news call")
        page = ident(e.get("evidence"))
        sources = e["articleSources"]
        require(isinstance(sources, list), "expected articleSources list")
        pages += 1
        for i, item in enumerate(sources):
            path = f"articles[{i}]"
            require(isinstance(item, dict) and item.get("path") == path, "article path/order mismatch")
            ref = (session, page, path)
            require(ref not in seen, "duplicate session, evidence and article path")
            seen.add(ref)
            article_id = ident(item.get("articleId"))
            kind, when, url = item.get("timeKind"), item.get("publishedAt"), item.get("url")
            flags = []
            if kind not in ("published", "available", "listed", None):
                flags.append("unknown_time_kind")
                kind = None
            if kind != "published":
                flags.append("publication_unconfirmed")
            if when is None:
                flags.append("missing_time")
            elif stamp(when) > cutoff:
                flags.append("source_time_after_cutoff")
            if url is None or url == "":
                flags.append("missing_url")
            else:
                require(isinstance(url, str) and url.strip(), "invalid URL field")
                urls[url].append(len(rows))
            articles[(session, article_id)].append(len(rows))
            rows.append({"session":session, "evidence":page, "path":path, "article_id":article_id,
                         "time_kind":kind, "source_time":when, "flags": flags})
    def duplicates(groups):
        return [ids for ids in groups.values() if len(ids) > 1]
    return {"as_of":cutoff.isoformat(), "pages":pages, "rows":rows,
            "same_url_row_indexes":duplicates(urls), "same_article_in_session":duplicates(articles),
            "news_without_metadata_lines":missing, "result":"metadata_only" if rows else "no_article_metadata",
            "claim_support_assessed":False, "independence_verified":False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("input", type=Path)
    p.add_argument("--events-as-of", help="Inspect TradingAgents JSONL at this timestamp instead of claim JSON")
    args = p.parse_args()
    try:
        with args.input.open(encoding="utf-8") as f:
            result = inspect_events(f, args.events_as_of) if args.events_as_of is not None else audit(load(f.read()))
        print(json.dumps(result, sort_keys=True, indent=2, allow_nan=False))
    except (ValueError, TypeError, OSError, RecursionError) as exc:
        print("Invalid audit input: " + (str(exc) if type(exc) is ValueError else type(exc).__name__),
              file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
