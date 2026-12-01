"""Solution 10, AI Value Ledger: recorded runs -> run records.

Reads solutions/10-.../reports/runs/<scenario>-<date>-<model>.json. Changes nothing.

These run files hold no answer key, no audit summary and no refusals. The only
check the file can support is that the agent's part ended with an accepted
hand-in. Whether its verdict on each ledger line was right is not checked here.
That needs an answer key per scenario, which is designed for the frozen set.
"""
from __future__ import annotations

from pathlib import Path

from .. import record as rr

SOLUTION = "10"
FOLDER = "solutions/10-ai-value-ledger"


def run_files(repo_root: Path) -> list[Path]:
    return sorted((Path(repo_root) / FOLDER / "reports" / "runs").glob("*.json"))


def read(path: Path, repo_root: Path) -> dict:
    data = rr.read_json(path)
    agents = [rr.agent_entry(r) for r in data["runs"]]
    return rr.build(
        solution=SOLUTION, path=path, repo_root=repo_root, decides=data["decides"],
        prepared_replies=False, agents=agents, checks=rr.ended_checks(agents),
        controls=rr.controls(data),
        audit={"records": None, "chain": "not in the run file"},
        seconds_to_page=data.get("seconds_to_page"), cost=None,
        extra={"answer_key": "none in the run file",
               "lines_flagged": len(data.get("flagged") or [])},
    )


def read_all(repo_root: Path) -> list[dict]:
    return [read(p, repo_root) for p in run_files(repo_root)]
