"""Constructed failure cases. These are logic checks, separate from model measurements."""
import json
from itertools import product

from .benchmark import CELLS, exhaustive


def binary_checks():
    """Check what the verification interface alone gives away."""
    positions = ("FIRST", "SECOND")
    results = []
    for truth in positions:
        wrong = next(p for p in positions if p != truth)
        for label, accepted in (("accurate", truth), ("inverted", wrong), ("missing", None)):
            events = exhaustive(lambda proposed: proposed == accepted)
            winner = events[-1]["choice"] if events[-1]["outcome"] == "verified" else None
            results.append(dict(truth=truth, verifier=label, winner=winner,
                                checks=len(events), correct=winner == truth))
    return results


def opposed_positions():
    """Two position-only agents can cover every shared display without reading a word."""
    def succeeds(a, b):
        # Peer A always picks the first position. B always picks the second.
        # The valid record starts FIRST and swaps iff the order bit is set.
        return a[0] == "0" or b[0] == "1"

    return dict(shared=sum(succeeds(c, c) for c in CELLS),
                independent=sum(succeeds(a, b) for a, b in product(CELLS, repeat=2)),
                failure=["100", "000"])


# Each tuple gives idealized observable categories, never a microscopic cause.
# The last two columns are alternative preparation histories at the same final field.
OBSERVABLES = ("resistance", "cool_then_field", "field_then_cool")
PREDICTIONS = {
    "lossless_A": ("below_resolution", "excluded", "retained"),
    "lossless_B": ("below_resolution", "excluded", "retained"),
    "equilibrium_exclusion": ("below_resolution", "excluded", "excluded"),
}
CLOSED = ("lossless_A", "lossless_B")
EXPANDED = (*CLOSED, "equilibrium_exclusion")


def interpret(models, observations, *, trusted=True):
    """Check a finite family. Keep missing measurements, contradictions and causes apart."""
    if not models or not set(models) <= PREDICTIONS.keys():
        raise ValueError("Supply a nonempty family of known models")
    unmodeled = sorted(observations.keys() - set(OBSERVABLES))
    if unmodeled:
        # Preserve the observation even when the local model lacks a coordinate.
        return dict(status="unmodeled_observation", observations=dict(observations),
                    unmodeled=unmodeled, compatible=None, discriminators=[], mechanism=None)
    for k, value in observations.items():
        allowed = ("below_resolution", "resolved") if k == "resistance" else ("excluded", "retained")
        if value not in allowed:
            raise ValueError("Omit missing observations and use explicit measured categories")
    if not trusted:
        return dict(status="audit_measurement", observations=observations,
                    compatible=None, discriminators=[], mechanism=None)
    fits = [m for m in models if all(PREDICTIONS[m][OBSERVABLES.index(k)] == v
                                     for k, v in observations.items())]
    discriminators = [k for i, k in enumerate(OBSERVABLES)
                      if k not in observations and len({PREDICTIONS[m][i] for m in fits}) > 1]
    return dict(status="no_fit" if not fits else "underdetermined" if len(fits) > 1
                else "compatible_description", observations=observations, compatible=fits,
                discriminators=discriminators, mechanism=None)


def horizon():
    early = dict(resistance="below_resolution")
    first = dict(**early, cool_then_field="excluded")
    later = dict(**first, field_then_cool="excluded")
    return {
        "resistance_only": interpret(CLOSED, early),
        "missing_coordinate": interpret(CLOSED, dict(**early, new_sensor_channel="trace-7")),
        "shared_horizon": interpret(CLOSED, first),
        "rival_admitted": interpret(EXPANDED, first),
        "protocol_uncertain": interpret(CLOSED, later, trusted=False),
        "closed_family": interpret(CLOSED, later),
        "expanded_family": interpret(EXPANDED, later),
        "retention_control": interpret(EXPANDED, dict(**first, field_then_cool="retained")),
    }


def missing_option():
    """All six agree on the same offered record. The true one was never offered."""
    votes = ["FIRST"] * 6
    truth = "UNLISTED"
    accepted = exhaustive(lambda choice: choice == truth)
    return dict(votes=votes, truth=truth, majority_correct=votes.count(truth) > 3,
                checks=accepted, unresolved=all(e["outcome"] == "rejected" for e in accepted))


if __name__ == "__main__":
    print(json.dumps(dict(verifiers=binary_checks(), position_only=opposed_positions(),
                          omission=missing_option(), thought_experiment=horizon()), indent=2))
