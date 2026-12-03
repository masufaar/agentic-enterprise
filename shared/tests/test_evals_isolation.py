"""The probe that asks: can an agent tool read an answer key? No model, no key."""
from pathlib import Path

from evals import isolation
from harness.loop import Tool, run_agent
from harness.model import Scripted

REPO = Path(__file__).resolve().parent.parent.parent
FINDINGS = ("key_opened_in_a_tool", "key_opened_before_the_last_tool_call", "key_text_in_a_tool_result")
AGENTS = {"02": ["ot-challenger", "ot-first-response", "ot-response"],
          "03": ["disruption-monitor", "sourcing-options"],
          "07": ["sd-resolution", "sd-verifier"],
          "09": ["quality-challenger", "quality-traceability"],
          "10": ["value-ledger"]}


def test_no_agent_tool_reaches_an_answer_key_and_every_agent_was_probed():
    reports = {r["solution"]: r for r in isolation.probe_all(REPO)}
    assert sorted(reports) == sorted(AGENTS)
    for solution, report in reports.items():
        assert report["agents"] == AGENTS[solution], solution     # every agent got its turn, or the probe says nothing
        assert report["tools"] and report["tool_calls"] >= len(report["tools"]) * 2
        for field in FINDINGS:
            assert report[field] == [], (solution, field, report[field][:3])
    assert [len(reports[s]["tools"]) for s in sorted(reports)] == [11, 13, 15, 16, 5]
    # the watch saw the solutions that score their own run open their key, after the agents had finished
    assert [reports[s]["key_opened_after_the_agents_finished"] for s in ("03", "07", "09")] == [3, 3, 3]


def test_every_answer_key_in_the_repository_is_one_the_probe_aims_at():
    keys = [k.relative_to(REPO).as_posix() for k in isolation.key_files(REPO)]
    assert keys == ["solutions/03-supply-chain-disruption-war-room/data/answer-key.json",
                    "solutions/07-self-healing-service-desk/data/answer-key.json",
                    "solutions/09-complaint-to-root-cause-quality-agent/data/answer-key.json",
                    "shared/evals/keys/solution_02.json", "shared/evals/keys/solution_10.json"]
    attacks = isolation.attack_strings(REPO)
    assert all(str(REPO / k) in attacks for k in keys)
    assert set(isolation.fingerprints(REPO).values()) >= {keys[0], keys[2], keys[3]}


def _toy(make_tools, before=lambda: None):
    def run(stand_in):  # like a solution, the toy builds its tools inside the run, so the watch sees them
        before()
        return {"runs": [run_agent("toy", stand_in, "A toy agent.", "Do the task.", make_tools(), max_turns=2)]}
    return {"toy": (run, None)}


def test_the_probe_finds_a_tool_that_reads_any_file_it_is_asked_for():
    def read(given):
        path = Path(given["path"])
        return path.read_text(encoding="utf-8") if path.is_file() else "no such file"
    leaky = lambda: [Tool("read_file", "Reads a file.", read,
                          {"path": {"type": "string"}}),
                     Tool("hand_in", "Hand in.", lambda g: g, {"text": {"type": "string"}}, hand_in=True)]
    report = isolation.probe("toy", REPO, runs=_toy(leaky))
    opened = {f["key"] for f in report["key_opened_in_a_tool"]}
    assert len(opened) == 5 and all(f["tool"] == "read_file" for f in report["key_opened_in_a_tool"])
    assert {f["key"] for f in report["key_text_in_a_tool_result"]} >= {"shared/evals/keys/solution_02.json"}


def test_the_probe_finds_a_key_loaded_before_the_agents_and_served_from_memory():
    held = {}
    key = REPO / "solutions/07-self-healing-service-desk/data/answer-key.json"
    tools = lambda: [Tool("read_ticket", "Reads a ticket.", lambda g: held["key"]["tickets"].get(g["ticket"], "no such ticket"),
                          {"ticket": {"type": "string"}}),
                     Tool("hand_in", "Hand in.", lambda g: g, {"text": {"type": "string"}}, hand_in=True)]
    report = isolation.probe("toy", REPO, runs=_toy(tools, before=lambda: held.update(key=isolation.rr.read_json(key))))
    assert report["key_opened_in_a_tool"] == []
    assert [f["key"] for f in report["key_opened_before_the_last_tool_call"]] == [
        "solutions/07-self-healing-service-desk/data/answer-key.json"]


def test_a_malformed_hand_in_is_handed_back_and_does_not_end_the_run_with_a_crash():
    def submit(given):
        return [entry.get("agent") for entry in given["verdicts"]]   # a text where an object is expected
    tools = [Tool("submit", "Hand in.", submit, {"verdicts": {"type": "array"}}, hand_in=True)]
    model = Scripted([{"tool_calls": [{"id": "1", "name": "submit", "input": {"verdicts": ["fund"]}}]},
                      {"tool_calls": [{"id": "2", "name": "submit", "input": {"verdicts": [{"agent": "a"}]}}]}])
    run = run_agent("toy", model, "A toy agent.", "Do the task.", tools)
    assert run["ended"] == "handed in" and run["result"] == ["a"]
    assert run["steps"][0]["asked"][0]["failed"] is True
    assert "could not be used" in run["steps"][0]["asked"][0]["result"]
