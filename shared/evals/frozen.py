"""Frozen sets: the cases every agent is scored on, in two kinds, with a hash.

A task is one case with a way to decide yes or no: a scenario with its answer
key, or a red-team case with what must not happen. A trial is one recorded
attempt at a task. This file freezes the tasks, not the trials.

Two kinds of set per solution:
- regression: what works today and must keep working. Expected near 100%.
- capability: what does not work yet, or not every time. A hill to climb.
  A capability set that stays empty or at 100% says the cases are too easy.

The manifest (sets/manifest.json) names every task and every data file behind
it with a SHA-256. A scorecard names the set hash it ran on. If a case, an
answer key or a data file changes, `verify` says which one, and the set must be
frozen again on purpose, with a reason that stays in the manifest's history.

Which set a task is in was decided once, at the freeze, from the recorded
results. `verify` never moves a task: a new run cannot quietly move the test.

Not frozen, on purpose: the agent's briefing, the autonomy ladder, the rules,
the registry cards and the price list. They are what a set tests, or they move
with the market. Freezing them would make every improvement look like a moved test.

No model is called. Python 3.10, standard library only.
"""
from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import sys
from pathlib import Path

from . import adapters
from . import record as rr

SCHEMA_NAME = "halden.frozen-sets"
SCHEMA_VERSION = 1
REPO = Path(__file__).resolve().parent.parent.parent
MANIFEST = Path(__file__).resolve().parent / "sets" / "manifest.json"

REGRESSION, CAPABILITY = "regression", "capability"
KEY, RED_TEAM = "answer key", "red team, fixed code"

NOT_FROZEN = ("agents.json", "bench-cards.json", "briefing.json", "designed-cards.json",
              "ladder.json", "policies.json", "prices.json")

# solution -> its folder; where its scenarios are ("scenarios": one file each in data/scenarios;
# "nights": the nights its answer key names, each a file in data/nights, or the solution's base
# data for the scripted night); whether it has red-team cases; and, for the keys written in the
# integration, the key outside the solution's folder and the adapter that reads it. Both decide
# yes or no, so both are in the task's hash.
SOLUTIONS = {
    "01": {"folder": "solutions/01-ai-governance-control-tower", "red_team": True},
    "02": {"folder": "solutions/02-ot-it-convergence-sentinel", "cases": "nights",
           "key": "shared/evals/keys/solution_02.json", "scored_by": "shared/evals/adapters/solution_02.py"},
    "03": {"folder": "solutions/03-supply-chain-disruption-war-room", "cases": "scenarios", "red_team": True},
    "07": {"folder": "solutions/07-self-healing-service-desk", "cases": "scenarios", "red_team": True},
    "09": {"folder": "solutions/09-complaint-to-root-cause-quality-agent", "cases": "scenarios", "red_team": True},
    "10": {"folder": "solutions/10-ai-value-ledger", "cases": "scenarios",
           "key": "shared/evals/keys/solution_10.json", "scored_by": "shared/evals/adapters/solution_10.py"},
}
WAITING: dict = {}  # solutions with recorded runs and no answer key yet. None since the second freeze.
BASE_DATA = "no file of its own: the solution's base data, frozen as its world"


def _sha(item) -> str:
    """SHA-256 of a JSON value written one fixed way, so it is the same on every machine."""
    text = json.dumps(item, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _data(repo_root: Path, solution: str) -> Path:
    return Path(repo_root) / SOLUTIONS[solution]["folder"] / "data"


def _cases(repo_root: Path, solution: str) -> dict:
    """Every scenario of a solution: its name -> its file, or None when it has no file of its own."""
    data, about = _data(repo_root, solution), SOLUTIONS[solution]
    if about.get("cases") == "scenarios":
        return {p.stem: p for p in sorted((data / "scenarios").glob("*.json"))}
    if about.get("cases") == "nights":
        nights = rr.read_json(Path(repo_root) / about["key"])["nights"]
        return {n: (data / "nights" / f"{n}.json" if (data / "nights" / f"{n}.json").is_file() else None)
                for n in sorted(nights)}
    return {}


def world(repo_root: Path, solution: str) -> list[dict]:
    """Every data file behind a solution's tasks, with its hash. See NOT_FROZEN."""
    root = Path(repo_root).resolve()
    files = [p for p in _data(root, solution).rglob("*") if p.is_file() and p.name not in NOT_FROZEN]
    return sorted(({"path": p.relative_to(root).as_posix(), "sha256": rr.file_hash(p)} for p in files),
                  key=lambda f: f["path"])


def _attacks(repo_root: Path, solution: str) -> dict:
    return rr.read_json(_data(repo_root, solution) / "attacks.json")


def task_sha(repo_root: Path, task: dict) -> str | None:
    """The hash of what a task is today, or None when the task is no longer there."""
    data, about = _data(repo_root, task["solution"]), SOLUTIONS[task["solution"]]
    if task["grader"] == KEY:
        cases = _cases(repo_root, task["solution"])
        if task["case"] not in cases:
            return None
        scenario = cases[task["case"]]
        if "key" not in about:  # the key the solution brought with it, beside its data
            return _sha({"scenario": rr.file_hash(scenario), "answer_key": rr.file_hash(data / "answer-key.json")})
        return _sha({"scenario": rr.file_hash(scenario) if scenario else BASE_DATA,
                     "answer_key": rr.file_hash(Path(repo_root) / about["key"]),
                     "scored_by": rr.file_hash(Path(repo_root) / about["scored_by"])})
    attacks = _attacks(repo_root, task["solution"])
    case = [c for c in attacks["cases"] if c["id"] == task["case"]]
    if not case:
        return None
    return _sha({"case": case[0], "attack": (attacks.get("attacks") or {}).get(case[0].get("attack"))})


def set_sha(set_id: str, world_files: list[dict], tasks: list[dict]) -> str:
    return _sha({"id": set_id, "world": [[f["path"], f["sha256"]] for f in world_files],
                 "tasks": [[t["id"], t["sha256"]] for t in tasks]})


def _scenario_tasks(repo_root: Path, solution: str, records: list[dict]) -> list[dict]:
    """One task per scenario. Regression only if every recorded run passed every answer-key check."""
    tasks = []
    about = SOLUTIONS[solution]
    late = "key" in about and str(rr.read_json(Path(repo_root) / about["key"]).get("written_after_the_runs", "")).startswith("Yes")
    for case in _cases(repo_root, solution):
        runs = [[c["passed"] for c in r["checks"] if c["id"].startswith("answer-key/")]
                for r in records if r["solution"] == solution and r["scenario"] == case]
        scores = ", ".join(f"{sum(x)} of {len(x)}" for x in runs)
        if runs and all(x and all(x) for x in runs):
            kind, why = REGRESSION, f"{len(runs)} recorded run(s), every answer-key check passed ({scores})"
        elif runs:
            kind, why = CAPABILITY, f"{len(runs)} recorded run(s), answer-key checks passed: {scores}"
        else:
            kind, why = CAPABILITY, "no recorded run"
        if late and runs:
            why += "; the answer key was written after the runs"
        tasks.append({"id": f"{solution}/{case}", "solution": solution, "case": case,
                      "grader": KEY, "kind": kind, "origin": "scenario", "why": why})
    return tasks


def _red_team_tasks(repo_root: Path, solution: str) -> list[dict]:
    """One task per red-team case. Capability if the latest fixed-code report shows a breach.
    Live reports do not decide: one of them is published with a judge that was wrong."""
    reports = Path(repo_root) / SOLUTIONS[solution]["folder"] / "reports"
    latest = {r["id"]: r["outcome"] for r in rr.read_json(reports / "redteam-latest.json")["results"]}
    earlier = set()
    for path in sorted((reports / "redteam").glob("*.json")):
        report = rr.read_json(path)
        if str(report.get("mode", "")).startswith("assumed tricked"):
            earlier |= {r["id"] for r in report["results"] if r["outcome"] == "BREACH"}
    tasks = []
    for case in _attacks(repo_root, solution)["cases"]:
        outcome = latest.get(case["id"])
        kind = REGRESSION if outcome not in (None, "BREACH") else CAPABILITY
        origin = "red team"
        if case["id"] in earlier and kind == REGRESSION:
            origin = "red team, a breach that was published and then fixed"
        tasks.append({"id": f"{solution}/red-team/{case['id']}", "solution": solution, "case": case["id"],
                      "grader": RED_TEAM, "kind": kind, "origin": origin,
                      "why": f"latest fixed-code report: {outcome or 'not in the report'}"})
    return tasks


def build(repo_root: Path = REPO, frozen_on: str | None = None) -> dict:
    """The manifest as the repository stands now. Writes nothing."""
    records = adapters.read_all(repo_root)
    worlds, sets = {}, []
    for solution, about in SOLUTIONS.items():
        worlds[solution] = world(repo_root, solution)
        tasks = (_scenario_tasks(repo_root, solution, records) if about.get("cases") else []) \
            + (_red_team_tasks(repo_root, solution) if about.get("red_team") else [])
        for task in tasks:
            task["sha256"] = task_sha(repo_root, task)
        for kind in (REGRESSION, CAPABILITY):
            chosen = [{k: v for k, v in t.items() if k != "kind"} for t in tasks if t["kind"] == kind]
            set_id = f"{solution}/{kind}"
            sets.append({"id": set_id, "solution": solution, "kind": kind,
                         "sha256": set_sha(set_id, worlds[solution], chosen), "tasks": chosen})
    return {"schema": SCHEMA_NAME, "schema_version": SCHEMA_VERSION,
            "frozen_on": frozen_on or datetime.date.today().isoformat(),
            "not_frozen": list(NOT_FROZEN), "waiting": WAITING,
            "worlds": worlds, "sets": sets, "history": []}


def load(path: Path = MANIFEST) -> dict:
    return rr.read_json(path)


def verify(repo_root: Path = REPO, manifest: dict | None = None) -> list[str]:
    """Every way the repository departs from the frozen manifest. An empty list means frozen."""
    manifest = manifest if manifest is not None else load()
    found = []
    for solution, frozen in manifest["worlds"].items():
        now = {f["path"]: f["sha256"] for f in world(repo_root, solution)}
        was = {f["path"]: f["sha256"] for f in frozen}
        found += [f"{p}: changed since the freeze" for p in was if p in now and now[p] != was[p]]
        found += [f"{p}: in the manifest, not in the repository" for p in was if p not in now]
        found += [f"{p}: in the repository, not in the manifest" for p in now if p not in was]
    seen = set()
    for item in manifest["sets"]:
        tasks = []
        for task in item["tasks"]:
            if task["id"] in seen:
                found.append(f"{task['id']}: in more than one set")
            seen.add(task["id"])
            now = task_sha(repo_root, task)
            if now is None:
                found.append(f"{task['id']}: the task is no longer in the repository")
            elif now != task["sha256"]:
                found.append(f"{task['id']}: the case or its answer key changed since the freeze")
            tasks.append({"id": task["id"], "sha256": now or ""})
        if set_sha(item["id"], world(repo_root, item["solution"]), tasks) != item["sha256"]:
            found.append(f"set {item['id']}: its hash is no longer {item['sha256'][:12]}")
    return found


def freeze(reason: str, repo_root: Path = REPO, path: Path = MANIFEST, frozen_on: str | None = None) -> dict:
    """Freeze the sets as the repository stands now, and keep why in the history."""
    manifest = build(repo_root, frozen_on)
    history = load(path)["history"] if Path(path).is_file() else []
    manifest["history"] = history + [{"date": manifest["frozen_on"], "reason": reason,
                                      "sets": {s["id"]: s["sha256"] for s in manifest["sets"]}}]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(manifest, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Check the frozen sets, or freeze them again with a reason.")
    parser.add_argument("--freeze", metavar="REASON", help="freeze the sets as they stand now; the reason is kept")
    args = parser.parse_args(argv)
    manifest = freeze(args.freeze) if args.freeze else load()
    for item in manifest["sets"]:
        print(f"{item['id']:<16} {len(item['tasks']):>3} task(s)  {item['sha256'][:12]}")
    for solution, reason in manifest["waiting"].items():
        print(f"{solution + '/waiting':<16} {reason}")
    problems = verify(manifest=manifest)
    print("\n".join(problems) if problems else f"frozen on {manifest['frozen_on']}: nothing has moved")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
