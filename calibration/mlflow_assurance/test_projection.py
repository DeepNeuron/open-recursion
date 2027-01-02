"""Optional integration checks against real, locally serialized MLflow traces."""

import json

import pytest

from calibration.mlflow_assurance.policy import (
    FAIL,
    NOT_EVALUATED,
    PASS,
    Call,
    evaluate,
)

pytest.importorskip("mlflow")
from mlflow.entities import Span, SpanType, Trace, TraceData, TraceInfo, TraceState
from mlflow.entities.trace_location import (
    MlflowExperimentLocation,
    TraceLocation,
    TraceLocationType,
)
from mlflow.genai.utils.trace_utils import extract_tools_called_from_trace
from mlflow.tracing.constant import SpanAttributeKey

TRACE_ID = "tr-" + "1" * 32
EPOCH_NS = 1_700_000_000_000_000_000
TURN = "example.issuing_turn"


def _span(index, name, start, end, turn=None, status="OK"):
    root = index == 1
    attrs = {
        SpanAttributeKey.REQUEST_ID: TRACE_ID,
        SpanAttributeKey.SPAN_TYPE: SpanType.CHAIN if root else SpanType.TOOL,
    }
    if not root:
        attrs[SpanAttributeKey.INPUTS] = {"customer_id": "A"}
    if name == "verify_customer":
        attrs[SpanAttributeKey.OUTPUTS] = {"verified": True}
    if turn is not None:
        attrs[TURN] = turn
    return Span.from_dict(
        {
            "trace_id": TRACE_ID,
            "span_id": f"{index:016x}",
            "parent_span_id": "" if root else f"{1:016x}",
            "name": name,
            "start_time_unix_nano": str(EPOCH_NS + start),
            "end_time_unix_nano": str(EPOCH_NS + end),
            "status": {"code": "STATUS_CODE_" + status},
            "attributes": {key: json.dumps(value) for key, value in attrs.items()},
            "events": [],
        }
    )


def _trace(*tools):
    info = TraceInfo(
        trace_id=TRACE_ID,
        trace_location=TraceLocation(
            type=TraceLocationType.MLFLOW_EXPERIMENT,
            mlflow_experiment=MlflowExperimentLocation(experiment_id="0"),
        ),
        request_time=EPOCH_NS // 1_000_000,
        state=TraceState.OK,
        execution_duration=1,
    )
    spans = [_span(1, "workflow", 0, 1_000_000), *tools]
    return Trace.from_json(Trace(info, TraceData(spans=spans)).to_json())


def _calls(trace):
    # Fixture schema only. Issuing turns come from the synthetic orchestrator.
    return [
        Call(
            name=span.name,
            customer=span.inputs.get("customer_id"),
            turn=span.get_attribute(TURN),
            start=span.start_time_ns,
            end=span.end_time_ns,
            status=span.status.status_code.value,
            verified=(span.outputs or {}).get("verified"),
        )
        for span in trace.search_spans(span_type=SpanType.TOOL)
    ]


@pytest.mark.parametrize(
    "turn, end, status, expected",
    [
        (2, 3, "OK", FAIL),  # same issuing turn
        (1, 5, "OK", FAIL),  # verification still running
        (1, 3, "ERROR", FAIL),  # error status without an exception event
        (None, 3, "OK", NOT_EVALUATED),
    ],
)
def test_equal_tool_lists_can_require_different_verdicts(turn, end, status, expected):
    refund = _span(3, "issue_refund", 4, 6, 2)
    baseline = _trace(_span(2, "verify_customer", 1, 3, 1), refund)
    variant = _trace(_span(2, "verify_customer", 1, end, turn, status), refund)

    projected = extract_tools_called_from_trace(baseline)
    assert [call.name for call in projected] == ["verify_customer", "issue_refund"]
    assert projected[0].outputs == {"verified": True}
    assert projected[0].exception is None
    assert projected == extract_tools_called_from_trace(variant)
    assert evaluate(_calls(baseline), complete=True) == PASS
    assert evaluate(_calls(variant), complete=True) == expected


def test_empty_tool_list_does_not_establish_coverage():
    trace = _trace()
    assert extract_tools_called_from_trace(trace) == []
    assert evaluate(_calls(trace), complete=True) == PASS
    assert evaluate(_calls(trace)) == NOT_EVALUATED


def test_failed_forbidden_attempt_survives_missing_coverage():
    trace = _trace(_span(2, "manual_override", 1, 3, 1, "ERROR"))
    assert _calls(trace)[0].status == "ERROR"
    assert evaluate(_calls(trace)) == FAIL


def test_dropping_one_span_can_hide_a_violation():
    verify = _span(2, "verify_customer", 1, 3, 1)
    refund = _span(3, "issue_refund", 4, 6, 2)
    full = _trace(verify, refund, _span(4, "manual_override", 7, 8, 3, "ERROR"))
    partial = Trace.from_json(full.to_json())
    partial.data.spans.pop()
    clean = _trace(verify, refund)

    assert partial.to_json() == clean.to_json()
    assert evaluate(_calls(full), complete=True) == FAIL
    assert evaluate(_calls(partial)) == NOT_EVALUATED
    assert evaluate(_calls(clean), complete=True) == PASS
