"""Run record -> spans named after the OpenTelemetry generative-AI conventions.

One run record becomes one trace: a span per agent part (invoke_agent) and,
under it, a span per tool call (execute_tool). The names and attribute keys
are those of the conventions as read on the project's main branch on
2 December 2026 (open-telemetry/semantic-conventions-genai, docs/gen-ai/
gen-ai-agent-spans.md and execute-tool.md). The conventions are in
"Development" status there and may change.

What this is not, yet:
- not an OTLP export. The recorded runs hold seconds per agent part but no
  clock time per call, so a span has no start and end time here, and a tool
  span has only its turn. Recording a clock time per call in the harness is
  designed; nothing is made up in its place.
- no content. The conventions make inputs, outputs, tool arguments and tool
  results opt-in; this export leaves them out, like the run record.

Keys under "halden." are our own and are not part of the conventions.
Python 3.10, standard library only.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

CONVENTIONS = {
    "name": "OpenTelemetry generative-AI semantic conventions",
    "source": "github.com/open-telemetry/semantic-conventions-genai, main branch",
    "read_on": "2026-12-02",
    "status": "Development",
}
OP_AGENT = "invoke_agent"
OP_TOOL = "execute_tool"
KIND = "INTERNAL"      # the agent runs in process, in our own harness
ERROR_OTHER = "_OTHER"  # the run file says a call failed, not why


def _id(text: str, hex_chars: int) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()[:hex_chars]


def spans(record: dict) -> list[dict]:
    """The spans of one run record, parents before children, in recorded order.
    Ids are derived from the run id, so the same record always gives the same ids."""
    run_id = record["run_id"]
    trace_id = _id(run_id, 32)
    out = []
    for part, agent in enumerate(record["agents"], start=1):
        agent_span = _id(f"{run_id}#{part}", 16)
        attributes = {
            "gen_ai.operation.name": OP_AGENT,
            "gen_ai.agent.name": agent["agent"],
            "gen_ai.request.model": agent["model"],
            "gen_ai.usage.input_tokens": agent["tokens_input"],
            "gen_ai.usage.output_tokens": agent["tokens_output"],
            "halden.run_id": run_id,
            "halden.ended": agent["ended"],
            "halden.turns": agent["turns"],
        }
        if agent["ended"] != "handed in":
            attributes["error.type"] = ERROR_OTHER
        out.append({"trace_id": trace_id, "span_id": agent_span, "parent_span_id": None,
                    "name": f"{OP_AGENT} {agent['agent']}", "kind": KIND,
                    "duration_seconds": agent["seconds"], "attributes": attributes})
        for n, call in enumerate(agent["tools"], start=1):
            attributes = {
                "gen_ai.operation.name": OP_TOOL,
                "gen_ai.tool.name": call["tool"],
                "gen_ai.agent.name": agent["agent"],
                "halden.turn": call["turn"],
            }
            if call["failed"]:
                attributes["error.type"] = ERROR_OTHER
            out.append({"trace_id": trace_id, "span_id": _id(f"{run_id}#{part}#{n}", 16),
                        "parent_span_id": agent_span,
                        "name": f"{OP_TOOL} {call['tool']}", "kind": KIND,
                        "duration_seconds": None, "attributes": attributes})
    return out


def export(records: list[dict]) -> dict:
    """All records as one document: which conventions, and the spans."""
    return {"conventions": CONVENTIONS,
            "spans": [span for record in records for span in spans(record)]}


def main(argv: list[str]) -> int:
    """python -m evals.trace <file.json>: write the spans of every recorded run."""
    if len(argv) != 2:
        print("usage: python -m evals.trace <output file.json>")
        return 2
    from .adapters import read_all
    repo_root = Path(__file__).resolve().parent.parent.parent
    document = export(read_all(repo_root))
    Path(argv[1]).write_text(json.dumps(document, indent=1), encoding="utf-8")
    print(f"{len(document['spans'])} spans written to {argv[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
