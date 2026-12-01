"""Solution 07, Self-Healing Service Desk: recorded runs -> run records.

Reads solutions/07-.../reports/runs/<scenario>-<date>-<model>[-run-b].json. Changes nothing.

The verifier answers three questions per closed ticket. The run file scores the
answers against the answer key as a count and a list of differences. The adapter
turns it into one yes/no check per answer compared ('cannot tell' is not compared,
as in the solution's own scoring), and refuses to go on if its count is not the
run's count. The answer key is read only to know which tickets it covers.

A check that failed stays failed here, also where the solution's README explains
the difference; the explanation belongs on the scorecard, not in the count.

Which agent a check speaks about: an answer -> sd-verifier;
how an agent's part ended -> that agent; the audit chain -> the whole run.
"""
from __future__ import annotations

from pathlib import Path

from .. import record as rr

SOLUTION = "07"
FOLDER = "solutions/07-self-healing-service-desk"
VERIFIER = "sd-verifier"
QUESTIONS = {
    "fix_held": "did the fix hold",
    "requester_entitled": "was the requester entitled",
    "record_matches": "does the record match what was done",
}


def run_files(repo_root: Path) -> list[Path]:
    return sorted((Path(repo_root) / FOLDER / "reports" / "runs").glob("*.json"))


def read(path: Path, repo_root: Path) -> dict:
    data = rr.read_json(path)
    in_key = rr.read_json(Path(repo_root) / FOLDER / "data" / "answer-key.json")["tickets"]
    differs = {(d["ticket"], d["question"]) for d in data["score"]["differences"]}
    agents = [rr.agent_entry(r) for r in data["runs"]]

    checks = []
    for finding in data["findings"]:
        ticket = finding["ticket"]
        if ticket not in in_key:
            continue
        for question, words in QUESTIONS.items():
            if finding["answers"][question] == "cannot tell":
                continue
            checks.append(rr.check(f"answer-key/{ticket}/{question}",
                                   f"ticket {ticket}: the verifier's answer to '{words}' agrees with the answer key",
                                   (ticket, question) not in differs, VERIFIER, "answer key"))
    rr.must_match("answers compared", len(checks), data["score"]["answers_compared"], path)
    rr.must_match("answers agreed", sum(c["passed"] for c in checks), data["score"]["agreed"], path)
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
