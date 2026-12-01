"""Solution 03, Supply Chain Disruption War Room: recorded runs -> run records.

Reads solutions/03-.../reports/runs/<scenario>-<date>-<model>.json. Changes nothing.

The run file gives the score of the monitor's assessments against the answer key
as a count and a list of differences. The adapter turns it into one yes/no check
per event compared, and refuses to go on if its count is not the run's count.
The answer key is read only to know which events it covers.

Which agent a check speaks about: an assessment -> disruption-monitor;
how an agent's part ended -> that agent; the audit chain -> the whole run.
"""
from __future__ import annotations

from pathlib import Path

from .. import record as rr

SOLUTION = "03"
FOLDER = "solutions/03-supply-chain-disruption-war-room"
MONITOR = "disruption-monitor"


def run_files(repo_root: Path) -> list[Path]:
    return sorted((Path(repo_root) / FOLDER / "reports" / "runs").glob("*.json"))


def read(path: Path, repo_root: Path) -> dict:
    data = rr.read_json(path)
    in_key = rr.read_json(Path(repo_root) / FOLDER / "data" / "answer-key.json")["events"]
    differs = {d["event"] for d in data["score"]["differences"]}
    agents = [rr.agent_entry(r) for r in data["runs"]]

    checks = [rr.check(f"answer-key/event-{event}",
                       f"the assessment of event {event} agrees with the answer key "
                       "(material or not, and the products it reaches)",
                       event not in differs, MONITOR, "answer key")
              for event in data["exposures"] if event in in_key]
    rr.must_match("events compared", len(checks), data["score"]["events_compared"], path)
    rr.must_match("events agreed", sum(c["passed"] for c in checks), data["score"]["agreed"], path)
    checks += rr.ended_checks(agents)
    checks.append(rr.audit_check(data["audit"]))

    return rr.build(
        solution=SOLUTION, path=path, repo_root=repo_root, decides=data["decides"],
        prepared_replies=False, agents=agents, checks=checks,
        controls=rr.controls(data), audit=dict(data["audit"]),
        seconds_to_page=data.get("seconds_to_page"),
        cost=None,  # the run file holds tokens only; the AI Value Ledger prices them
        extra={"ladder_moves": len(data.get("moves") or [])},
    )


def read_all(repo_root: Path) -> list[dict]:
    return [read(p, repo_root) for p in run_files(repo_root)]
