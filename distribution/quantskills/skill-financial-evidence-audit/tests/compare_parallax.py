# SPDX-License-Identifier: GPL-3.0-only
"""Optional cross-check using a user-supplied Open Recursion checkout."""
from calibration.hermes_desk.p014.benchmark import CASES, PORTS, qualifies, render, replay
from scripts.audit import audit


def compare():
    panels = replay()["cases"]
    expected = {"original_disclosed", "original_masked", "faults_disclosed", "faults_masked"}
    if set(panels) != expected or len(CASES) != 24:
        raise ValueError("Unexpected benchmark version")
    for key, rows in panels.items():
        condition, visibility = key.split("_")
        for case, row in zip(CASES, rows, strict=True):
            feeds, roots = render(case, condition)
            if visibility == "masked":
                roots = PORTS
            records = []
            for i, (feed, origin) in enumerate(zip(feeds, roots, strict=True)):
                records.append({
                    "id": str(i), "origin": origin,
                    "observed_at": "2026-12-26T12:30:00Z",
                    "available_at": "2026-12-26T12:30:05Z",
                    "status": "valid" if feed.receipt in ("direct", "delayed") else feed.receipt,
                    "stance": "supports" if qualifies(feed) else "opposes",
                })
            result = audit({
                "claim_id": "venue-threshold", "as_of": "2026-12-26T12:30:30Z",
                "max_age_seconds": 30, "min_origins": 3, "records": records,
            })
            if row["case"] != case[0] or (len(result["supporting_origins"]) >= 3) != row["metadata"]:
                raise AssertionError((key, case[0]))
        print(key, len(rows), "matched threshold comparisons")


if __name__ == "__main__":
    compare()
