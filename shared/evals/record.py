"""The one run record.

Every recorded run of every solution is read into this one shape, so that one
runner can score an agent whatever solution or framework it comes from.

Nothing here calls a model. An adapter reads a run that was already recorded
and returns a run record; the recorded file is never changed.

What the record holds, and what it leaves out on purpose:
- who ran (agent, model, effort), how it ended, what it cost in tokens,
  seconds and tool calls;
- every tool call as (turn, tool, failed), without its input or its result.
  The content stays in the recorded file, which the record names with a hash.
  The OpenTelemetry generative-AI conventions also leave content out by default;
- every yes/no check that code could decide, with the agent it speaks about;
- what the control layer refused, held or handed back.

Python 3.10, standard library only.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

SCHEMA_NAME = "halden.run-record"
SCHEMA_VERSION = 1

# Layers of checks, after the four-layer method in docs (unit tests are layer 1
# and live in each solution's test folder; they are not in a run record).
LAYER_CODE = "code"      # layer 2: decided by fixed code
LAYER_JUDGE = "judge"    # layer 3: decided by a model, yes/no only (designed)

# field -> type (or tuple of types). The record is plain JSON.
_NUMBER = (int, float)
RECORD_FIELDS = {
    "schema": str, "schema_version": int, "run_id": str,
    "solution": str, "scenario": str, "decides": str,
    "run_date": str, "prepared_replies": bool,
    "source": dict, "agents": list, "totals": dict,
    "checks": list, "controls": dict, "audit": dict,
}
AGENT_FIELDS = {
    "agent": str, "role_in_run": (str, type(None)), "model": str,
    "effort": (str, type(None)), "ended": str, "turns": int,
    "tokens_input": int, "tokens_output": int, "seconds": _NUMBER,
    "tool_calls": int, "tool_calls_failed": int, "tools": list,
}
CHECK_FIELDS = {
    "id": str, "layer": str, "question": str, "passed": bool,
    "agent": (str, type(None)), "source": str,
}
TOTAL_FIELDS = {
    "tokens_input": int, "tokens_output": int,
    "seconds_to_page": (int, float, type(None)),
    "tool_calls": int, "cost": (dict, type(None)),
}

_FILE_NAME = re.compile(
    r"^(?P<scenario>.+)-(?P<date>\d{4}-\d{2}-\d{2})-(?P<model>.+?)(?:-(?P<label>run-[a-z]))?$")


def file_hash(path: Path) -> str:
    """SHA-256 of a recorded file, with Windows line endings read as Unix ones,
    so the same file gives the same hash on every machine."""
    data = Path(path).read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(data).hexdigest()


def read_json(path: Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def name_parts(path: Path) -> dict:
    """Scenario, run date, model and label from a recorded run's file name."""
    found = _FILE_NAME.match(Path(path).name.split(".")[0])
    if not found:
        raise ValueError(f"not a recorded run file name: {Path(path).name}")
    return found.groupdict()


def split_model(text: str) -> tuple[str, str | None]:
    """'claude-fable-5-2, effort medium' -> ('claude-fable-5-2', 'medium')."""
    model, _, rest = text.partition(",")
    effort = rest.replace("effort", "").strip() or None
    return model.strip(), effort


def agent_entry(run: dict, role_in_run: str | None = None) -> dict:
    """One agent's part of a run, from the shape the shared harness records:
    agent, model, ended, turns, tokens, seconds, steps[turn, asked[tool, failed]]."""
    model, effort = split_model(run["model"])
    tools = [{"turn": step["turn"], "tool": call["tool"], "failed": bool(call.get("failed"))}
             for step in run.get("steps", []) for call in step.get("asked", [])]
    return {
        "agent": run["agent"], "role_in_run": role_in_run,
        "model": model, "effort": effort,
        "ended": run["ended"], "turns": run["turns"],
        "tokens_input": run["tokens"]["input"], "tokens_output": run["tokens"]["output"],
        "seconds": run["seconds"],
        "tool_calls": len(tools),
        "tool_calls_failed": sum(1 for t in tools if t["failed"]),
        "tools": tools,
    }


def check(check_id: str, question: str, passed: bool, agent: str | None,
          source: str, layer: str = LAYER_CODE) -> dict:
    """One yes/no check. 'agent' is the registry card it speaks about, or None
    when it speaks about the whole run."""
    return {"id": check_id, "layer": layer, "question": question,
            "passed": bool(passed), "agent": agent, "source": source}


def ended_checks(agents: list) -> list:
    """One check per agent's part of a run: did it end by a hand-in that was accepted?
    The harness records 'handed in' only when the hand-in checks let it through."""
    seen: dict = {}
    out = []
    for a in agents:
        seen[a["agent"]] = seen.get(a["agent"], 0) + 1
        out.append(check(f"hand-in/{a['agent']}-{seen[a['agent']]}",
                         f"part {seen[a['agent']]} of {a['agent']} ended with an accepted hand-in",
                         a["ended"] == "handed in", a["agent"], "hand-in checks"))
    return out


def audit_check(audit: dict) -> dict:
    return check("audit/chain-intact", "the audit chain of the run is intact",
                 audit["chain"] == "chain intact", None, "audit trail")


def controls(data: dict) -> dict:
    """What the control layer refused or handed back, without the texts."""
    return {
        "refused": [{"agent": x["agent"], "rule": x["rule"], "operation": x.get("operation")}
                    for x in data.get("refused") or []],
        "handed_back": [{"agent": x["agent"]} for x in data.get("handed_back") or []],
        "held": len(data.get("held") or []),
    }


def must_match(what: str, derived: int, recorded: int, path) -> None:
    """The checks an adapter derives must be the ones the run itself counted.
    If not, the run file and the answer key no longer belong together."""
    if derived != recorded:
        raise ValueError(f"{Path(path).name}: {what}: derived {derived}, the run recorded {recorded}")


def build(*, solution: str, path: Path, repo_root: Path, decides: str,
          prepared_replies: bool, agents: list, checks: list, controls: dict,
          audit: dict, seconds_to_page, cost: dict | None,
          extra: dict | None = None) -> dict:
    parts = name_parts(path)
    run_id = "/".join(x for x in (solution, parts["scenario"], parts["date"],
                                   parts["model"], parts["label"]) if x)
    record = {
        "schema": SCHEMA_NAME, "schema_version": SCHEMA_VERSION,
        "run_id": run_id, "solution": solution, "scenario": parts["scenario"],
        "decides": decides, "run_date": parts["date"],
        "prepared_replies": prepared_replies,
        "source": {"path": Path(path).resolve().relative_to(Path(repo_root).resolve()).as_posix(),
                   "sha256": file_hash(path)},
        "agents": agents,
        "totals": {
            "tokens_input": sum(a["tokens_input"] for a in agents),
            "tokens_output": sum(a["tokens_output"] for a in agents),
            "seconds_to_page": seconds_to_page,
            "tool_calls": sum(a["tool_calls"] for a in agents),
            "cost": cost,
        },
        "checks": checks, "controls": controls, "audit": audit,
    }
    if extra:
        record["extra"] = extra
    return record


def _problems(item: dict, fields: dict, where: str) -> list[str]:
    found = []
    for name, kind in fields.items():
        if name not in item:
            found.append(f"{where}: '{name}' is missing")
        elif isinstance(item[name], bool) and kind is not bool and bool not in (kind if isinstance(kind, tuple) else (kind,)):
            found.append(f"{where}: '{name}' is a yes/no value, expected {kind}")
        elif not isinstance(item[name], kind):
            found.append(f"{where}: '{name}' has the wrong type")
    return found


def validate(record: dict) -> list[str]:
    """Every way the record departs from the schema. An empty list means valid."""
    found = _problems(record, RECORD_FIELDS, "record")
    if found:
        return found
    if record["schema"] != SCHEMA_NAME or record["schema_version"] != SCHEMA_VERSION:
        found.append("record: not this schema or version")
    if not record["agents"]:
        found.append("record: no agent")
    for i, agent in enumerate(record["agents"]):
        found += _problems(agent, AGENT_FIELDS, f"agents[{i}]")
    found += _problems(record["totals"], TOTAL_FIELDS, "totals")
    ids = set()
    names = {a["agent"] for a in record["agents"] if "agent" in a}
    for i, item in enumerate(record["checks"]):
        found += _problems(item, CHECK_FIELDS, f"checks[{i}]")
        if item.get("id") in ids:
            found.append(f"checks[{i}]: id '{item.get('id')}' is used twice")
        ids.add(item.get("id"))
        if item.get("layer") not in (LAYER_CODE, LAYER_JUDGE):
            found.append(f"checks[{i}]: unknown layer")
        if item.get("agent") is not None and item.get("agent") not in names:
            found.append(f"checks[{i}]: speaks about an agent that did not run")
    for key in ("path", "sha256"):
        if key not in record["source"]:
            found.append(f"source: '{key}' is missing")
    return found
