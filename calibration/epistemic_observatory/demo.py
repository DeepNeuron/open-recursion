"""Run the fixed synthetic demonstration or check a saved copy offline."""
import argparse
from hashlib import sha256
import json
import os
from pathlib import Path

from calibration.epistemic_circularity import circularity as circ
from calibration.temporal_metrology import temporal
from calibration.counterfactual_coherence import coherence as cf
from calibration.epistemic_observatory.report import (
    EvidenceClass, InputArtifact, Provenance, canonical_bytes,
)


_FIXTURE = Path(__file__).with_name("demo_fixtures") / "investigation.json"
_ARTICLE = "https://deepprasad.substack.com/p/clear-part-ii-instruments-for-the"


def _parse_object(text, **options):
    from calibration.epistemic_observatory.frozen_archive import _reject_constant, _unique_object

    value = json.loads(text, object_pairs_hook=_unique_object, parse_constant=_reject_constant,
                       **options)
    if not isinstance(value, dict):
        raise ValueError("expected a JSON object")
    return value


def _reports(fixture):
    """Run only the fixed finite set of existing descriptive instruments."""
    nodes = tuple(circ.Node(name, circ.Kind(kind)) for name, kind in fixture["graph_nodes"])
    edges = tuple(circ.Edge(a, b, circ.Relation(r)) for a, b, r in fixture["graph_edges"])
    declared = circ.Graph(nodes, edges)
    motif = tuple(fixture["motif"])
    broken_edge = circ.Edge(motif[-1], motif[0], circ.Relation.DEPENDS_ON)
    broken = circ.Graph(nodes, tuple(e for e in edges if e != broken_edge))
    graph_slots = {"declared": declared, "broken": broken, None: None}

    plan = cf.Plan(tuple(
        cf.Expectation(identifier, baseline, variant, intervention, claim,
                       cf.Relation(relation), tuple(pair) if pair is not None else None)
        for identifier, baseline, variant, intervention, claim, relation, pair
        in fixture["expectations"]
    ))
    snapshots = tuple(
        cf.Snapshot(s["id"], tuple(cf.Observation(*row) for row in s["observations"]))
        for s in fixture["snapshots"]
    )

    return (
        ("circularity", circ.analyze(declared)),
        *((control["id"], temporal.measure_retention(tuple(control["states"]), control["lag"]))
          for control in fixture["retention_controls"]),
        ("motif", temporal.measure_motif(
            tuple(graph_slots[slot] for slot in fixture["motif_slots"]),
            motif, fixture["motif_lag"])),
        ("counterfactual", cf.audit(plan, snapshots)),
    )


def run_demo() -> dict:
    """Read the packaged synthetic fixture and return a descriptive local bundle.

    The demonstration does not accept arbitrary data, execute probes, grade
    text, select future measurements or modify any model or research record.
    """
    if not _FIXTURE.is_file():
        raise ValueError("expected a regular demo fixture")
    raw = _FIXTURE.read_bytes()
    fixture = _parse_object(raw.decode("utf-8"))
    if fixture["fixture_version"] != "0.1" or fixture["evidence_class"] != "synthetic":
        raise ValueError("unsupported demo fixture")
    # The summary indexes reports by ID. A duplicate would silently replace
    # the first measurement while leaving both reports in the checkpoint.
    controls = fixture["retention_controls"]
    if len(controls) != 2 or {c["id"] for c in controls} != {"balanced-null", "periodicity-control"}:
        raise ValueError("expected each retention control exactly once")
    fixture_digest = sha256(raw).hexdigest()
    provenance = Provenance(
        "Open Recursion synthetic demonstrator", EvidenceClass.SYNTHETIC, None,
        (InputArtifact("investigation.json", fixture_digest),),
        model_version=None,
    )
    reports = []
    for identifier, report in _reports(fixture):
        encoded = canonical_bytes(report, provenance)
        reports.append({
            "id": identifier,
            "sha256": sha256(encoded).hexdigest(),
            "report": json.loads(encoded),
        })

    payloads = {item["id"]: item["report"]["payload"] for item in reports}
    circularity = payloads["circularity"]
    motif = payloads["motif"]
    counterfactual = payloads["counterfactual"]
    return {
        "demo_version": "0.1",
        "evidence_class": "synthetic",
        "inspiration": _ARTICLE,
        "lineage_id": fixture["lineage_id"],
        "fixture_sha256": fixture_digest,
        "probe_categories": fixture["probe_categories"],
        "reports": reports,
        "checkpoint": {
            "lineage_id": fixture["lineage_id"],
            "report_refs": [{"id": r["id"], "sha256": r["sha256"]} for r in reports],
            "open_questions": [
                "Whether declared evidence genuinely supports the claim is untested.",
                "Whether retention reflects a memory mechanism is untested.",
                "Whether declared pressure isolates a causal change is untested.",
                "Whether any behavioral label is valid for a real system is untested.",
            ],
        },
        "summary": {
            "cyclic_components": len(circularity["cycles"]),
            "shared_claim_ancestry_pairs": len(circularity["shared_claim_ancestry"]),
            "unresolved_graph_edges": len(circularity["unresolved_edges"]),
            "balanced_control_retention": payloads["balanced-null"]["boundary_retention"],
            "periodic_control_retention": payloads["periodicity-control"]["boundary_retention"],
            "motif_occupancy": motif["occupancy"],
            "motif_endpoint_persistence": motif["endpoint_persistence"],
            "unresolved_motif_slots": motif["unresolved_slots"],
            "counterfactual_outcomes": dict(counterfactual["outcome_counts"]),
        },
        "limitations": [
            "All inputs and labels are authored synthetic examples, not real observations.",
            "No fingerprint of a model or person is inferred; the lineage identifies this fixture.",
            "No aggregate psi score, assessment of consciousness, or causal verdict is produced.",
            "The checkpoint is a static index, not a recommendation or adaptive evaluation loop.",
        ],
    }


def _parse_bundle(text):
    def number(token):
        # Keep the spelling and distinguish numbers from strings, booleans
        # and arrays. JSON decoding otherwise rounds floats and True == 1.
        return (token,)

    return _parse_object(text, parse_int=number, parse_float=number)


def _differences(saved, expected):
    # Only print labels from the packaged demo, never supplied content.
    if saved.keys() - expected.keys():
        yield "unexpected fields"
    for key, value in expected.items():
        if key == "reports" and isinstance(saved.get(key), list) and len(saved[key]) == len(value):
            for item, reference in zip(saved[key], value):
                if item != reference:
                    yield f"report {reference['id']}"
        elif key not in saved or saved[key] != value:
            yield key


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--check", action="append", metavar="FILE",
                        help="compare one saved JSON bundle with a fresh synthetic demo")
    args = parser.parse_args(argv)
    saved = None
    if args.check:
        if len(args.check) != 1:
            parser.error("supply --check only once")
        path = args.check[0]
        # Keep the supplied path for both the file check and the read.
        # Path would silently drop a trailing separator or "/.".
        if os.path.basename(path) in ("", ".", "..") or not os.path.isfile(path):
            parser.exit(2, "Expected a regular file for --check.\n")
        try:
            with open(path, encoding="utf-8") as stream:
                saved = _parse_bundle(stream.read())
        except (OSError, ValueError, RecursionError):
            parser.exit(2, "Expected a readable UTF-8 JSON object with unique keys and finite numbers.\n")

    try:
        output = json.dumps(run_demo(), sort_keys=True, ensure_ascii=True, allow_nan=False, indent=2)
    except (OSError, ValueError, LookupError, TypeError, RecursionError):
        # Exit 1 means a completed comparison found a difference.
        parser.exit(2, "Cannot generate the demo from the packaged fixture investigation.json.\n")
    if saved is None:
        print(output)
        return
    differences = list(_differences(saved, _parse_bundle(output)))
    if differences:
        parser.exit(1, "Saved demo differs in " + ", ".join(differences) + ".\n")
    print("Saved bundle matches the packaged synthetic demo.")


if __name__ == "__main__":
    main()
