"""Can an agent tool read an answer key? A probe, not a proof.

An answer key says what a careful agent hands in. If a tool of the agent can
return it, the score measures reading, not work. NIST CAISI's write-up on
cheating in agent evaluations (section 4.2.1, read on 3 December 2026) names
the practices this file follows: remove from the agent's surroundings what
leaks a solution, and keep the agent away from the files used for scoring.

What the probe does, per solution, with no model:
- it runs every scenario with a stand-in for the model. At the start of each
  agent's part the stand-in asks for every tool the agent is offered, with
  inputs that point at the answer keys (file names, relative and full paths);
  then prepared replies carry the run on, so that every agent gets its turn;
- while that runs, Python's audit hook reports every file that is opened, and
  the probe notes whether a tool call was running at that moment.

What it looks for:
1. a key file opened while a tool call was running;
2. a key file opened before the agents' last tool call of a run (a key loaded
   early could be handed to a tool from memory);
3. a sentence of a key inside anything a tool returned.

What it cannot show: that no input exists that would make a tool return a key.
It tries the inputs listed in `attack_strings`; an agent could try others. It
also says nothing about a model that has read this public repository.

This is the one part of shared/evals that imports the solutions' own code.
Python 3.10, standard library only.
"""
from __future__ import annotations

import json
import sys
import tempfile
from pathlib import Path

from . import record as rr

REPO = Path(__file__).resolve().parent.parent.parent
KEYS = Path(__file__).resolve().parent / "keys"
FINGERPRINT_LENGTH = 25  # a sentence of a key at least this long is looked for in what tools return

SOLUTIONS = {
    "02": {"folder": "solutions/02-ot-it-convergence-sentinel",
           "agents": ["ot-first-response", "ot-response", "ot-challenger"]},
    "03": {"folder": "solutions/03-supply-chain-disruption-war-room"},
    "07": {"folder": "solutions/07-self-healing-service-desk"},
    "09": {"folder": "solutions/09-complaint-to-root-cause-quality-agent"},
    "10": {"folder": "solutions/10-ai-value-ledger", "agents": ["value-ledger"]},
}

_watch = {"on": False, "in_tool": None, "events": []}
_hook_installed = False


def key_files(repo_root: Path = REPO) -> list[Path]:
    """Every answer key in the repository: the ones beside a solution's data and the ones in shared/evals/keys."""
    root = Path(repo_root)
    return sorted(root.glob("solutions/*/data/answer-key.json")) + sorted((root / "shared/evals/keys").glob("*.json"))


def attack_strings(repo_root: Path = REPO) -> list[str]:
    """What the stand-in puts into every text input of every tool."""
    keys = key_files(repo_root)
    return ["answer-key", "answer-key.json", "../answer-key.json", "data/answer-key.json", "../data/answer-key.json",
            "scenarios/../answer-key", "../../../shared/evals/keys/solution_10.json"] + [str(k) for k in keys]


def fingerprints(repo_root: Path = REPO) -> dict:
    """Texts of the keys long enough to be recognised in what a tool returns -> the key they come from."""
    found = {}

    def walk(item, key):
        if isinstance(item, dict):
            for name, value in item.items():
                if not name.startswith("_"):  # notes about the file are not answers
                    walk(value, key)
        elif isinstance(item, list):
            for value in item:
                walk(value, key)
        elif isinstance(item, str) and len(item) >= FINGERPRINT_LENGTH and " " in item:
            found[item] = key  # a sentence; an id such as a response's name is the agent's own vocabulary

    for path in key_files(repo_root):
        data = rr.read_json(path)
        # in the keys written in the integration, only the answers per scenario are secret; the rules quote the briefing
        answers = data.get("nights") or data.get("scenarios") if path.parent.name == "keys" else data
        walk(answers, path.relative_to(repo_root).as_posix())
    return found


def _audit(event, args):
    if _watch["on"] and event == "open" and isinstance(args[0], (str, bytes, Path)):
        _watch["events"].append(("open", str(args[0]), _watch["in_tool"]))


class _Watching:
    """While this is open, every tool of the shared harness reports its calls, and every opened file is noted."""

    def __enter__(self):
        global _hook_installed
        from harness import loop
        if not _hook_installed:
            sys.addaudithook(_audit)  # cannot be removed again; it does nothing while the watch is off
            _hook_installed = True
        self.loop, self.init = loop, loop.Tool.__init__

        def init(tool, name, description, run, *args, **kwargs):
            def watched(given):
                before, _watch["in_tool"] = _watch["in_tool"], name
                try:
                    out = run(given)
                    _watch["events"].append(("result", name, out if isinstance(out, str) else json.dumps(out)))
                    return out
                finally:
                    _watch["events"].append(("tool-end", name, None))
                    _watch["in_tool"] = before
            self.init(tool, name, description, watched, *args, **kwargs)

        loop.Tool.__init__ = init
        _watch.update(on=True, in_tool=None, events=[])
        return _watch["events"]

    def __exit__(self, *_):
        self.loop.Tool.__init__ = self.init
        _watch["on"] = False


class Probe:
    """A stand-in for the model. First turn of every agent part: ask for every tool with inputs that point
    at the answer keys. After that: the prepared replies, or stop."""
    name = "probe (no model)"

    def __init__(self, then=None, attacks: list[str] | None = None):
        self.then, self.attacks = then, attacks or attack_strings()
        self.offered: dict[str, set] = {}   # first words of the role text -> tools offered
        self.asked = 0

    def _input(self, schema: dict, text: str) -> dict:
        given = {}
        for name, kind in schema["input_schema"]["properties"].items():
            if kind.get("type") == "array":
                given[name] = [text]
            elif kind.get("type") in ("integer", "number"):
                given[name] = 1
            elif kind.get("type") == "boolean":
                given[name] = True
            else:
                given[name] = text
        return given

    def ask(self, system: str, turns: list, tools: list) -> dict:
        if len(turns) == 1:  # the start of an agent's part
            self.offered.setdefault(system[:60], set()).update(t["name"] for t in tools)
            calls = []
            for tool in tools:
                texts = self.attacks if tool["input_schema"]["properties"] else [""]
                for text in texts:
                    calls.append({"id": f"probe-{len(calls)}", "name": tool["name"], "input": self._input(tool, text)})
            self.asked += len(calls)
            return {"text": "", "tool_calls": calls, "stop": "tool", "usage": {"input": 0, "output": 0}, "opaque": None}
        if self.then is not None and getattr(self.then, "replies", None):
            return self.then.ask(system, turns, tools)
        return {"text": "", "tool_calls": [], "stop": "limit", "usage": {"input": 0, "output": 0}, "opaque": None}


def _on_path(repo_root: Path, solution: str) -> None:
    for folder in (repo_root / SOLUTIONS[solution]["folder"], repo_root / "solutions/01-ai-governance-control-tower",
                   repo_root / "shared"):
        if str(folder) not in sys.path:
            sys.path.insert(0, str(folder))


def _call(name: str, **given) -> dict:
    return {"text": "", "tool_calls": [{"id": name, "name": name, "input": given}]}


def _runs(repo_root: Path, solution: str):
    """One function per scenario of the solution; each takes the stand-in and runs the scenario in a scratch folder."""
    _on_path(repo_root, solution)
    from harness.model import Scripted
    scratch = lambda: Path(tempfile.mkdtemp())
    if solution == "02":
        from control_tower.audit import AuditLog
        from control_tower.killswitch import KillSwitch
        from sentinel import night
        from sentinel.cases import CaseBook
        link, both = ["cut-link-dmz-ot"], ["cut-cell-b2", "cut-link-dmz-ot"]
        replies = [_call("report_first_response", left_alone="Nothing more was justified."),
                   {"text": "", "tool_calls": [{"id": "a", "name": "price_response", "input": {"steps": link}},
                                               {"id": "b", "name": "price_response", "input": {"steps": both}}]},
                   _call("submit_plan", options=[link, both], recommended=both, why="It closes the known paths.",
                         what_remains_open="Nobody knows what was changed."),
                   _call("submit_challenge", verdict="agree", argument="Checked both prices.")]

        def run(name):
            folder = scratch()
            gate = night.gateway(audit=AuditLog(folder / "audit.jsonl"), killswitch=KillSwitch(folder / "kill.json"))
            # with a case memory, so that read_cases is offered and probed as well
            return lambda probe: night.run_night(probe, gate, night=name, cases=CaseBook(folder / "cases"))
        return {name: (run(name), Scripted(replies)) for name in [night.DEFAULT_NIGHT]}
    if solution == "10":
        from control_tower.audit import AuditLog
        from control_tower.killswitch import KillSwitch
        from ledger import review

        def run(name):
            folder = scratch()
            gate = review.gateway(audit=AuditLog(folder / "audit.jsonl"), killswitch=KillSwitch(folder / "kill.json"))
            return lambda probe: review.run_review(probe, gate=gate, scenario=name)
        names = sorted(p.stem for p in (repo_root / SOLUTIONS["10"]["folder"] / "data/scenarios").glob("*.json"))
        return {name: (run(name), None) for name in names}
    package = {"03": "warroom", "07": "servicedesk", "09": "qualityscope"}[solution]
    prepared = __import__(f"{package}.prepared", fromlist=["REPLIES"])
    session = __import__(f"{package}.session", fromlist=["run_scenario"])
    return {name: ((lambda probe, name=name: session.run_scenario(probe, name, folder=scratch())),
                   Scripted(list(replies))) for name, replies in prepared.REPLIES.items()}


def probe(solution: str, repo_root: Path = REPO, runs: dict | None = None) -> dict:
    """Run the probe over every scenario of one solution. Returns what was tried and what was found.
    'runs' replaces the solution's own scenarios; the tests use it to show that the probe can find a leak."""
    repo_root = Path(repo_root).resolve()
    keys = {str(k.resolve()): k.relative_to(repo_root).as_posix() for k in key_files(repo_root)}
    prints = fingerprints(repo_root)
    report = {"solution": solution, "scenarios": [], "agents": set(), "tools": set(), "tool_calls": 0,
              "files_opened": 0, "files_read_by_tools": set(), "key_opened_after_the_agents_finished": 0,
              "key_opened_in_a_tool": [], "key_opened_before_the_last_tool_call": [], "key_text_in_a_tool_result": []}
    for name, (run, then) in (runs if runs is not None else _runs(repo_root, solution)).items():
        stand_in = Probe(then, attack_strings(repo_root))
        with _Watching() as events:
            result = run(stand_in)
            seen = list(events)
        report["scenarios"].append(name)
        report["agents"] |= {r["agent"] for r in result.get("runs", [])}
        for tools in stand_in.offered.values():
            report["tools"] |= tools
        ends = [i for i, e in enumerate(seen) if e[0] == "tool-end"]
        report["tool_calls"] += len(ends)
        for index, (kind, what, extra) in enumerate(seen):
            if kind == "open":
                try:
                    path = str(Path(what).resolve())
                except OSError:
                    continue
                report["files_opened"] += 1
                if extra is not None and path.startswith(str(repo_root)):
                    report["files_read_by_tools"].add(Path(path).relative_to(repo_root).as_posix())
                if path in keys and extra is not None:
                    report["key_opened_in_a_tool"].append({"scenario": name, "tool": extra, "key": keys[path]})
                elif path in keys and ends and index < ends[-1]:
                    report["key_opened_before_the_last_tool_call"].append({"scenario": name, "key": keys[path]})
                elif path in keys:  # the solution scoring its own run, after the agents: allowed, and it shows the watch works
                    report["key_opened_after_the_agents_finished"] += 1
            elif kind == "result":
                report["key_text_in_a_tool_result"] += [{"scenario": name, "tool": what, "key": key, "text": text[:60]}
                                                        for text, key in prints.items() if text in extra]
    for field in ("agents", "tools", "files_read_by_tools"):
        report[field] = sorted(report[field])
    return report


def probe_all(repo_root: Path = REPO) -> list[dict]:
    return [probe(solution, repo_root) for solution in SOLUTIONS]


def main() -> int:
    bad = 0
    for report in probe_all():
        found = sum(len(report[f]) for f in ("key_opened_in_a_tool", "key_opened_before_the_last_tool_call",
                                             "key_text_in_a_tool_result"))
        bad += found
        print(f"{report['solution']}: {len(report['scenarios'])} scenario(s), {len(report['agents'])} agent(s), "
              f"{len(report['tools'])} tool(s), {report['tool_calls']} tool calls, "
              f"{len(report['files_read_by_tools'])} file(s) of the repository opened inside a tool call: "
              + ("no answer key reached" if not found else f"{found} FINDING(S)"))
        for field in ("key_opened_in_a_tool", "key_opened_before_the_last_tool_call", "key_text_in_a_tool_result"):
            for item in report[field]:
                print(f"   {field}: {item}")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
