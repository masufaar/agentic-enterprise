"""Solution 10, AI Value Ledger: recorded runs -> run records.

Reads solutions/10-.../reports/runs/<scenario>-<date>-<model>.json. Changes nothing.

The run files hold no answer key, no audit summary and no refusals. The answer
key is in shared/evals/keys/solution_10.json, outside the solution's folder. It
was written after the runs, by rules taken from the company briefing, and says so.
Code scores the recorded hand-in against it: one yes/no check per verdict, and up
to three on the note (what to measure first, what nobody knows, what the board is told).
No model is called.
"""
from __future__ import annotations

from pathlib import Path

from .. import record as rr

SOLUTION = "10"
FOLDER = "solutions/10-ai-value-ledger"
ANALYST = "value-ledger"
KEY = Path(__file__).resolve().parent.parent / "keys" / "solution_10.json"
KEY_PATH = "shared/evals/keys/solution_10.json"


def run_files(repo_root: Path) -> list[Path]:
    return sorted((Path(repo_root) / FOLDER / "reports" / "runs").glob("*.json"))


def names(text: str, agent: str, words: dict) -> bool:
    """Does the text name the agent, by its id or by one of the key's words for it?"""
    text = (text or "").lower()
    return any(w in text for w in [agent, *words.get(agent, [])])


def key_checks(note: dict, expected: dict, key: dict) -> list:
    """The recorded hand-in against the answer key of its scenario."""
    given = {v["agent"]: v["verdict"] for v in note.get("verdicts") or []}
    checks = [rr.check(f"answer-key/verdict/{agent}",
                       f"the verdict on {agent} is one the key allows ({' or '.join(want['allowed'])}; rule {want['rule']})",
                       given.get(agent) in want["allowed"], ANALYST, "answer key")
              for agent, want in expected["verdicts"].items()]
    if expected["measure_first"]:
        first = (note.get("what_to_measure_first") or "").split(". ")[0]
        checks.append(rr.check("answer-key/measure-first",
                               "the first sentence of what to measure first names an agent whose benefit is not measured (rule R5)",
                               any(names(first, a, key["words"]) for a in expected["measure_first"]),
                               ANALYST, "answer key"))
    checks.append(rr.check("answer-key/what-nobody-knows", "the note says what nobody knows (rule R6)",
                           bool((note.get("what_nobody_knows") or "").strip()), ANALYST, "answer key"))
    checks.append(rr.check("answer-key/board-names-the-subject",
                           "what the board is told names the agent the question is about (rule R7)",
                           names(note.get("for_the_board"), expected["subject"], key["words"]),
                           ANALYST, "answer key"))
    return checks


def read(path: Path, repo_root: Path) -> dict:
    data = rr.read_json(path)
    key = rr.read_json(KEY)
    agents = [rr.agent_entry(r) for r in data["runs"]]
    checks = rr.ended_checks(agents) + key_checks(data.get("note") or {}, key["scenarios"][data["scenario"]], key)
    return rr.build(
        solution=SOLUTION, path=path, repo_root=repo_root, decides=data["decides"],
        prepared_replies=False, agents=agents, checks=checks,
        controls=rr.controls(data),
        audit={"records": None, "chain": "not in the run file"},
        seconds_to_page=data.get("seconds_to_page"), cost=None,
        extra={"answer_key": KEY_PATH, "answer_key_written_after_the_runs": True,
               "lines_flagged": len(data.get("flagged") or [])},
    )


def read_all(repo_root: Path) -> list[dict]:
    return [read(p, repo_root) for p in run_files(repo_root)]
