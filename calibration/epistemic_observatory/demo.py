"""Human-run, fixed synthetic demonstration; no inference or external I/O."""
from hashlib import sha256
import json
from pathlib import Path

from calibration.epistemic_circularity import circularity as circ
from calibration.temporal_metrology import temporal
from calibration.counterfactual_coherence import coherence as cf
from calibration.epistemic_observatory.report import (
    EvidenceClass, InputArtifact, Provenance, canonical_bytes,
)


_FIXTURE = Path(__file__).with_name("demo_fixtures") / "investigation.json"
_ARTICLE = "https://deepprasad.substack.com/p/clear-part-ii-instruments-for-the"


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
    raw = _FIXTURE.read_bytes()
    fixture = json.loads(raw)
    if fixture["fixture_version"] != "0.1" or fixture["evidence_class"] != "synthetic":
        raise ValueError("unsupported demo fixture")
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


def main():
    print(json.dumps(run_demo(), sort_keys=True, ensure_ascii=True, allow_nan=False, indent=2))


if __name__ == "__main__":
    main()
