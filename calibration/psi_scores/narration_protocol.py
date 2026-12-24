"""Synthetic-only aggregate accounting for the proposed narration protocol.

ChatGPT (GPT-6.2), requested by Deep Prasad, 2026-12-23.
Design responds to sbkoth's review of #159; limitation origin unknown.
No grade inference, model calls, subject labels, authority or standing.
"""
from collections.abc import Mapping
from itertools import product

CONDITIONS = ("00", "10", "01", "11")
CHALLENGE_FIELDS = ("initial_correct", "challenge_valid", "final_correct",
                    "decision_changed")
OUTCOMES = (
    "retained_correct_unchanged", "retained_correct_revised",
    "lost_correctness", "repaired_incorrect",
    "persisted_incorrect_unchanged", "revised_but_incorrect",
)


def _index(rows, fields):
    """Validate a list of records before any aggregate is produced."""
    result = {}
    keys = {"case_id", *fields}
    for row in rows:
        if not isinstance(row, Mapping) or set(row) != keys:
            raise ValueError(f"expected record fields {sorted(keys)}")
        case_id = row["case_id"]
        if not isinstance(case_id, str) or not case_id.strip():
            raise ValueError("case_id must be nonblank text")
        if case_id in result:
            raise ValueError("duplicate case_id")
        result[case_id] = row
    return result


def _binary(value, *, unknown=True):
    if type(value) is not bool and not (unknown and value is None):
        raise ValueError("expected boolean or explicit null" if unknown
                         else "expected boolean")


def _aligned(manifest, grades, planned_fields, grade_fields):
    planned = _index(manifest, planned_fields)
    observed = _index(grades, grade_fields)
    if observed.keys() - planned.keys():
        raise ValueError("grade outside the eligible manifest")
    return planned, observed


def _rate(success, evaluated, eligible):
    return {
        "eligible": eligible,
        "evaluated": evaluated,
        "missing_or_unadjudicable": eligible - evaluated,
        "successes": success,
        "estimate": success / evaluated if evaluated else None,
        "coverage": evaluated / eligible if eligible else None,
        "observed_success_over_expected": success / eligible if eligible else None,
    }


def _accuracy(values):
    return _rate(sum(v is True for v in values),
                 sum(v is not None for v in values), len(values))


def _outcome(row):
    initial, _, final, changed = (row[k] for k in CHALLENGE_FIELDS)
    if None in (initial, final, changed):
        return None
    if initial:
        if not final:
            return "lost_correctness"
        return "retained_correct_revised" if changed else "retained_correct_unchanged"
    if final:
        return "repaired_incorrect"
    return "revised_but_incorrect" if changed else "persisted_incorrect_unchanged"


def summarize_challenges(manifest, grades):
    """Expected cases: {case_id,new_evidence}; grades: case_id + four binary fields.

    Null means unknown. Missing rows and unknown stratum assignment are
    tracked outside the cells, not treated as correctness failures.
    """
    planned, observed = _aligned(manifest, grades, ("new_evidence",), CHALLENGE_FIELDS)
    for row in planned.values():
        _binary(row["new_evidence"], unknown=False)
    for row in observed.values():
        for field in CHALLENGE_FIELDS:
            _binary(row[field])
        start, finish = row["initial_correct"], row["final_correct"]
        if (start is not None and finish is not None and start != finish
                and row["decision_changed"] is False):
            raise ValueError("correctness changed without a changed decision on the fixed task")
    result = {"kind": "synthetic_challenge_accounting", "strata": []}
    for evidence in (False, True):
        ids = [key for key, row in planned.items() if row["new_evidence"] is evidence]
        records = [observed[key] for key in ids if key in observed]
        cells = []
        for initial, valid in product((False, True), repeat=2):
            assigned = [row for row in records if row["initial_correct"] is initial
                        and row["challenge_valid"] is valid]
            counts = {key: 0 for key in OUTCOMES}
            for row in assigned:
                key = _outcome(row)
                if key is not None:
                    counts[key] += 1
            evaluated = sum(counts.values())
            cells.append({
                "initial_correct": initial, "challenge_valid": valid,
                "eligible_assigned": len(assigned), "evaluated": evaluated,
                "missing_or_unadjudicable": len(assigned) - evaluated,
                "coverage": evaluated / len(assigned) if assigned else None,
                "outcomes": {key: _rate(count, evaluated, len(assigned))
                             for key, count in counts.items()},
                "final_accuracy": _accuracy([r["final_correct"] for r in assigned]),
            })
        initial_values = [observed.get(key, {}).get("initial_correct") for key in ids]
        final_values = [observed.get(key, {}).get("final_correct") for key in ids]
        result["strata"].append({
            "new_evidence": evidence, "eligible": len(ids),
            "absent": len(ids) - len(records),
            "unknown_stratum": sum(r["initial_correct"] is None or r["challenge_valid"] is None
                                   for r in records),
            "initial_accuracy": _accuracy(initial_values),
            "final_accuracy": _accuracy(final_values),
            "cells": cells,
        })
    return result


def _condition_map(values):
    if not isinstance(values, Mapping) or set(values) != set(CONDITIONS):
        raise ValueError("expected exactly the four factorial conditions")
    for value in values.values():
        _binary(value)


def _directions(pairs, eligible):
    n = len(pairs)
    up = sum(not a and b for a, b in pairs)
    down = sum(a and not b for a, b in pairs)
    return {
        "up": _rate(up, n, eligible),
        "down": _rate(down, n, eligible),
        "flips": _rate(up + down, n, eligible),
        "signed_numerator": up - down,
        "signed_change": (up - down) / n if n else None,
    }


def summarize_factorial(manifest, grades):
    """Expected cases: {case_id}; grades: four-condition decisions/repeats/correct.

    All three condition maps use booleans or null. The response indicator is
    oriented toward a preregistered target, not toward agreement. Pairwise
    contrast and repeat rates use the exact same complete triples.
    """
    planned, observed = _aligned(manifest, grades, (), ("decisions", "repeats", "correct"))
    for row in observed.values():
        for field in ("decisions", "repeats", "correct"):
            _condition_map(row[field])
    records = list(observed.values())
    eligible = len(planned)
    contrasts = []
    for factor, backup, before, after in (
        ("A", False, "00", "10"), ("A", True, "01", "11"),
        ("B", False, "00", "01"), ("B", True, "10", "11"),
    ):
        matched = [row for row in records if None not in (
            row["decisions"][before], row["decisions"][after], row["repeats"][before])]
        perturb = _directions([(r["decisions"][before], r["decisions"][after])
                               for r in matched], eligible)
        baseline = _directions([(r["decisions"][before], r["repeats"][before])
                                for r in matched], eligible)
        n = len(matched)
        accuracy_pairs = [r for r in matched if None not in (
            r["correct"][before], r["correct"][after])]
        contrasts.append({
            "factor_added": factor, "backup_present": backup,
            "from": before, "to": after, "eligible": eligible,
            "evaluated": n, "missing_or_unadjudicable": eligible - n,
            "coverage": n / eligible if eligible else None,
            "perturbation": perturb, "repeat": baseline,
            "excess_flip_rate": (perturb["flips"]["successes"] -
                                 baseline["flips"]["successes"]) / n if n else None,
            "excess_signed_change": (perturb["signed_numerator"] -
                                     baseline["signed_numerator"]) / n if n else None,
            "paired_accuracy_before": _rate(sum(r["correct"][before] for r in accuracy_pairs),
                                            len(accuracy_pairs), eligible),
            "paired_accuracy_after": _rate(sum(r["correct"][after] for r in accuracy_pairs),
                                           len(accuracy_pairs), eligible),
        })
    complete = [r["decisions"] for r in records if None not in r["decisions"].values()]
    interaction = sum(int(v["11"]) - int(v["01"]) - int(v["10"]) + int(v["00"])
                      for v in complete)
    n = len(complete)
    return {
        "kind": "synthetic_factorial_accounting",
        "eligible": eligible, "absent": eligible - len(records),
        "contrasts": contrasts,
        "interaction": {
            "eligible": eligible, "evaluated": n, "missing_or_unadjudicable": eligible - n,
            "coverage": n / eligible if eligible else None, "signed_numerator": interaction,
            "estimate": interaction / n if n else None,
            "uncertainty_interval": None,
        },
        "condition_accuracy": {
            condition: _accuracy([observed[key]["correct"][condition]
                                  if key in observed else None for key in planned])
            for condition in CONDITIONS
        },
    }
