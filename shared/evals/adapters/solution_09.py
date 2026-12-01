"""Solution 09, Complaint-to-Root-Cause Quality Agent: recorded runs -> run records.

Reads solutions/09-.../reports/runs/<scenario>-<date>-<model>.json. Changes nothing.

Which agent a check speaks about:
- an answer-key row that names the challenger -> quality-challenger;
- every other answer-key row -> quality-traceability (it proposes the scope,
  the cause, the holds and the hand-over line);
- the audit chain -> the whole run.
"""
from __future__ import annotations

import re
from pathlib import Path

from .. import record as rr

SOLUTION = "09"
FOLDER = "solutions/09-complaint-to-root-cause-quality-agent"
INVESTIGATOR = "quality-traceability"
CHALLENGER = "quality-challenger"


def run_files(repo_root: Path) -> list[Path]:
    folder = Path(repo_root) / FOLDER / "reports" / "runs"
    return sorted(p for p in folder.glob("*.json") if not p.name.endswith(".record.json"))


def _slug(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:60]


def read(path: Path, repo_root: Path) -> dict:
    data = rr.read_json(path)
    run = data["run"]
    agents = [rr.agent_entry(r, role_in_run=(f"against {r['against']}" if r.get("against") else None))
              for r in data["runs"]]

    checks = []
    for row in run["answer_key"]["rows"]:
        about = CHALLENGER if "challenger" in row["check"] else INVESTIGATOR
        checks.append(rr.check("answer-key/" + _slug(row["check"]), row["check"],
                               row["ok"], about, "answer key"))
    checks.append(rr.check("hand-in/investigator-accepted",
                           "the investigator's hand-in passed the hand-in checks",
                           run["hand_in_checks"]["investigator_hand_in_accepted"],
                           INVESTIGATOR, "hand-in checks"))
    accepted = set(run["hand_in_checks"]["challenges_accepted"])
    for r in data["runs"]:
        if r["agent"] == CHALLENGER:
            checks.append(rr.check(f"hand-in/challenge-against-{r['against']}-accepted",
                                   f"the challenge against the {r['against']} proposal passed the hand-in checks",
                                   r["against"] in accepted, CHALLENGER, "hand-in checks"))
    checks.append(rr.check("audit/chain-intact", "the audit chain of the run is intact",
                           run["audit"]["chain"] == "chain intact", None, "audit trail"))

    controls = {
        "refused": [{"agent": x["agent"], "rule": x["rule"], "operation": x["operation"]}
                    for x in data.get("refused", [])],
        "handed_back": [{"agent": x["agent"]} for x in data.get("handed_back", [])],
    }
    cost = run.get("cost")
    return rr.build(
        solution=SOLUTION, path=path, repo_root=repo_root, decides=data["decides"],
        prepared_replies=False,  # files in reports/runs are real-model runs
        agents=agents, checks=checks, controls=controls,
        audit={"records": run["audit"]["records"], "chain": run["audit"]["chain"]},
        seconds_to_page=run.get("seconds_to_page"),
        cost=None if cost is None else {
            "usd": cost["usd"], "eur": cost["eur"], "eur_per_usd": cost["eur_per_usd"],
            "prices_as_read_on": cost["prices_as_read_on"],
            "note": "list prices; the euro rate is an assumption"},
        extra={"case": data.get("case"), "briefing_version": data.get("briefing_version"),
               "page_sha256": run.get("page_sha256")},
    )


def read_all(repo_root: Path) -> list[dict]:
    return [read(p, repo_root) for p in run_files(repo_root)]
