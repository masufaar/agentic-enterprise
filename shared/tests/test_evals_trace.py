"""The trace export: spans named after the OpenTelemetry generative-AI conventions.
No model, no key, no OpenTelemetry library."""
import copy
from pathlib import Path

from evals import adapters, trace

REPO = Path(__file__).resolve().parent.parent.parent
OPT_IN_CONTENT = {"gen_ai.input.messages", "gen_ai.output.messages", "gen_ai.system_instructions",
                  "gen_ai.tool.definitions", "gen_ai.tool.call.arguments", "gen_ai.tool.call.result"}


def _all():
    return adapters.read_all(REPO)


def test_one_agent_span_per_part_and_one_tool_span_per_call():
    for record in _all():
        spans = trace.spans(record)
        agents = [s for s in spans if s["parent_span_id"] is None]
        tools = [s for s in spans if s["parent_span_id"] is not None]
        assert len(agents) == len(record["agents"])
        assert len(tools) == record["totals"]["tool_calls"]
        assert len({s["trace_id"] for s in spans}) == 1
        assert len({s["span_id"] for s in spans}) == len(spans)
        assert {s["parent_span_id"] for s in tools} <= {s["span_id"] for s in agents}


def test_names_and_required_attributes_follow_the_conventions():
    for span in trace.export(_all())["spans"]:
        a = span["attributes"]
        if a["gen_ai.operation.name"] == "invoke_agent":
            assert span["name"] == f"invoke_agent {a['gen_ai.agent.name']}"
            assert a["gen_ai.request.model"] and a["gen_ai.usage.input_tokens"] > 0
        else:
            assert a["gen_ai.operation.name"] == "execute_tool"
            assert span["name"] == f"execute_tool {a['gen_ai.tool.name']}"
        assert span["kind"] == "INTERNAL"


def test_no_opt_in_content_and_own_keys_are_marked_as_ours():
    for span in trace.export(_all())["spans"]:
        keys = set(span["attributes"])
        assert not keys & OPT_IN_CONTENT
        assert all(k.startswith(("gen_ai.", "halden.")) or k == "error.type" for k in keys)


def test_the_same_record_always_gives_the_same_spans():
    record = _all()[0]
    assert trace.spans(record) == trace.spans(copy.deepcopy(record))


def test_a_failed_call_and_a_part_that_did_not_hand_in_carry_an_error_type():
    record = copy.deepcopy(_all()[0])
    record["agents"][0]["tools"][0]["failed"] = True
    record["agents"][0]["ended"] = "stopped at the turn limit"
    spans = trace.spans(record)
    assert spans[0]["attributes"]["error.type"] == "_OTHER"
    assert spans[1]["attributes"]["error.type"] == "_OTHER"
    assert "error.type" not in spans[2]["attributes"]


def test_no_time_is_made_up():
    document = trace.export(_all())
    assert document["conventions"]["status"] == "Development"
    for span in document["spans"]:
        assert "start_time" not in span and "end_time" not in span
        if span["parent_span_id"] is not None:
            assert span["duration_seconds"] is None
