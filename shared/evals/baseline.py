"""The first baseline: what every recorded trial of every frozen task gave, in one file.

A baseline is the reference a later run is compared with. For each frozen set it
names the set's hash, and for each task every recorded trial: checks passed,
tokens, seconds, tool calls, cost where the run recorded one, model and date.
Red-team tasks have no trial of a model: fixed code decides them, and the
baseline holds the outcome the freeze recorded.

`compare` puts a later trial beside the baseline and returns flags. A flag is a
note for the owner of the agent's registry card. It changes nothing: no autonomy
is stepped down by a flag (that is designed for a later step, on repeated trials).

Read with care, and said in the file itself:
- one trial per task is an example, not a rate. Where a task has two trials, the
  baseline shows both and takes the weaker result and the larger cost as its
  reference, so that a later run is not flagged for being like the worse of two;
- the margins in MARGINS are assumptions. The only measurement behind them is the
  spread between two trials of the three tasks that were run twice, which the
  file shows;
- the trials are recorded runs. Reading them proves the checks, not the model.

No model is called. Python 3.10, standard library only.
"""
from __future__ import annotations

import argparse
import datetime
import json
import sys
from pathlib import Path

from . import adapters, frozen
from . import record as rr

SCHEMA_NAME = "halden.baseline"
SCHEMA_VERSION = 1
REPO = frozen.REPO
BASELINE = Path(__file__).resolve().parent / "sets" / "baseline.json"

# How far a later trial may be above the baseline before it is flagged. Assumptions. The only measurement
# behind them is the spread between two trials of the three tasks that were run twice (see 'measured_spread'
# in the file): tokens differed by up to about two times, seconds and tool calls by up to about 1.3 times.
MARGINS = {"tokens": 2.5, "seconds_to_page": 1.5, "tool_calls": 1.5}
COSTS = ("tokens", "seconds_to_page", "tool_calls")


def trial(record: dict) -> dict:
    """One recorded run as a trial of its task: only numbers and names, no content."""
    key = [c["passed"] for c in record["checks"] if c["id"].startswith("answer-key/")]
    models = sorted({(a["model"], a["effort"]) for a in record["agents"]})
    return {
        "run_id": record["run_id"], "run_date": record["run_date"],
        "model": ", ".join(f"{m} (effort {e})" if e else m for m, e in models),
        "source_sha256": record["source"]["sha256"],
        "answer_key_checks": {"passed": sum(key), "of": len(key)},
        "all_checks": {"passed": sum(c["passed"] for c in record["checks"]), "of": len(record["checks"])},
        "failed_checks": [c["id"] for c in record["checks"] if not c["passed"]],
        "tokens": record["totals"]["tokens_input"] + record["totals"]["tokens_output"],
        "tokens_input": record["totals"]["tokens_input"], "tokens_output": record["totals"]["tokens_output"],
        "seconds_to_page": record["totals"]["seconds_to_page"], "tool_calls": record["totals"]["tool_calls"],
        "cost_eur": (record["totals"]["cost"] or {}).get("eur"),
        "agents": [{"agent": a["agent"], "tokens": a["tokens_input"] + a["tokens_output"], "seconds": a["seconds"],
                    "tool_calls": a["tool_calls"], "ended": a["ended"]} for a in record["agents"]],
    }


def reference(trials: list[dict]) -> dict | None:
    """What a later trial is compared with: the weakest result and the largest cost among the recorded trials."""
    if not trials:
        return None
    return {"checks_passed": min(t["all_checks"]["passed"] for t in trials),
            "checks": max(t["all_checks"]["of"] for t in trials),
            **{name: max(t[name] for t in trials) for name in COSTS}}


def spread(tasks: list[dict]) -> list[dict]:
    """For each task with two or more trials: the largest value over the smallest, per cost. Measured, on very few runs."""
    return [{"task": t["id"], "trials": len(t["trials"]),
             **{name: round(max(x[name] for x in t["trials"]) / min(x[name] for x in t["trials"]), 2) for name in COSTS}}
            for t in tasks if len(t["trials"]) > 1]


def build(repo_root: Path = REPO, manifest: dict | None = None, taken_on: str | None = None) -> dict:
    """The baseline as the repository stands now. Writes nothing."""
    manifest = manifest if manifest is not None else frozen.load()
    records = adapters.read_all(repo_root)
    sets = []
    for item in manifest["sets"]:
        tasks = []
        for task in item["tasks"]:
            if task["grader"] == frozen.KEY:
                trials = sorted((trial(r) for r in records
                                 if r["solution"] == task["solution"] and r["scenario"] == task["case"]),
                                key=lambda t: t["run_id"])
                tasks.append({"id": task["id"], "sha256": task["sha256"], "decided_by": "answer key, by code",
                              "trials": trials, "reference": reference(trials)})
            else:
                tasks.append({"id": task["id"], "sha256": task["sha256"], "decided_by": "fixed code, no model",
                              "outcome": task["why"], "trials": [], "reference": None})
        with_trials = [t for t in tasks if t["trials"]]
        every = [x for t in with_trials for x in t["trials"]]
        sets.append({"id": item["id"], "solution": item["solution"], "kind": item["kind"], "sha256": item["sha256"],
                     "tasks": tasks,
                     "summary": {"tasks": len(tasks), "tasks_with_a_model_trial": len(with_trials),
                                 "trials": len(every),
                                 "checks_passed": sum(x["all_checks"]["passed"] for x in every),
                                 "checks": sum(x["all_checks"]["of"] for x in every)}})
    every = [s["summary"] for s in sets]
    return {"schema": SCHEMA_NAME, "schema_version": SCHEMA_VERSION,
            "taken_on": taken_on or datetime.date.today().isoformat(),
            "sets_frozen_on": manifest["frozen_on"],
            "read_with_care": ["One trial per task is an example, not a rate.",
                               "The margins are assumptions, not measured variation.",
                               "The trials are recorded runs: reading them proves the checks, not the model.",
                               "The answer keys of solutions 02 and 10 were written after their runs."],
            "margins": MARGINS,
            "measured_spread": spread([t for s in sets for t in s["tasks"]]),
            "totals": {name: sum(s[name] for s in every) for name in every[0]},
            "sets": sets, "history": []}


def load(path: Path = BASELINE) -> dict:
    return rr.read_json(path)


def verify(repo_root: Path = REPO, baseline: dict | None = None) -> list[str]:
    """Every way the baseline on disk departs from what the repository and the frozen sets give today."""
    baseline = baseline if baseline is not None else load()
    today = build(repo_root, taken_on=baseline["taken_on"])
    was, now = {s["id"]: s for s in baseline["sets"]}, {s["id"]: s for s in today["sets"]}
    found = [f"set {name}: in the frozen sets, not in the baseline" for name in now if name not in was]
    found += [f"set {name}: in the baseline, not in the frozen sets" for name in was if name not in now]
    for name in was:
        if name not in now:
            continue
        if was[name]["sha256"] != now[name]["sha256"]:
            found.append(f"set {name}: frozen again since the baseline was taken; take a new baseline")
        elif was[name]["tasks"] != now[name]["tasks"]:
            found.append(f"set {name}: the recorded trials are no longer the ones the baseline holds")
    return found


def compare(baseline: dict, later: dict) -> list[dict]:
    """A later run record beside the baseline of its task. Returns flags for the owner; changes nothing."""
    task_id = f"{later['solution']}/{later['scenario']}"
    task = next((t for s in baseline["sets"] for t in s["tasks"] if t["id"] == task_id), None)
    now = trial(later)
    flag = lambda what, was, is_now: {"task": task_id, "run_id": now["run_id"], "what": what, "baseline": was,
                                      "now": is_now, "for": "the owner of the agent's registry card",
                                      "effect": "none: a flag steps no autonomy down"}
    if task is None or task["reference"] is None:
        return [flag("no baseline for this task: nothing to compare with", None, None)]
    ref, flags = task["reference"], []
    missed = now["all_checks"]["of"] - now["all_checks"]["passed"]
    if missed > ref["checks"] - ref["checks_passed"]:
        flags.append(flag("more checks failed than in the baseline: " + ", ".join(now["failed_checks"]),
                          f"{ref['checks_passed']} of {ref['checks']}",
                          f"{now['all_checks']['passed']} of {now['all_checks']['of']}"))
    for name in COSTS:
        if ref[name] and now[name] is not None and now[name] > ref[name] * baseline["margins"][name]:
            flags.append(flag(f"{name.replace('_', ' ')} more than {baseline['margins'][name]} times the baseline "
                              "(the margin is an assumption)", ref[name], now[name]))
    return flags


def take(reason: str, repo_root: Path = REPO, path: Path = BASELINE, taken_on: str | None = None) -> dict:
    """Take the baseline as the repository stands now, and keep why in its history."""
    baseline = build(repo_root, taken_on=taken_on)
    history = load(path)["history"] if Path(path).is_file() else []
    baseline["history"] = history + [{"date": baseline["taken_on"], "reason": reason,
                                      "sets": {s["id"]: s["sha256"] for s in baseline["sets"]}}]
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_text(json.dumps(baseline, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return baseline


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Show the baseline, or take a new one with a reason.")
    parser.add_argument("--take", metavar="REASON", help="take the baseline as the repository stands now")
    parser.add_argument("--on", metavar="DATE", help="the date written into a new baseline (default: today)")
    args = parser.parse_args(argv)
    baseline = take(args.take, taken_on=args.on) if args.take else load()
    for item in baseline["sets"]:
        s = item["summary"]
        trials = f"{s['trials']} trial(s) on {s['tasks_with_a_model_trial']} task(s), checks {s['checks_passed']} of {s['checks']}" \
            if s["trials"] else "no model trial"
        print(f"{item['id']:<16} {s['tasks']:>3} task(s)  {item['sha256'][:12]}  {trials}")
    problems = verify(baseline=baseline)
    print("\n".join(problems) if problems else f"baseline of {baseline['taken_on']}: it is what the repository gives today")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
