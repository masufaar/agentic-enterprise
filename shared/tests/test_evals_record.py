"""The one run record, and the adapter of solution 09 over its recorded runs.
No model, no key: the adapter only reads files that are already in the repository."""
import copy
from pathlib import Path

from evals import record as rr
from evals.adapters import solution_09

REPO = Path(__file__).resolve().parent.parent.parent


def _records():
    return solution_09.read_all(REPO)


def test_solution_09_has_three_recorded_runs_and_each_gives_a_valid_record():
    records = _records()
    assert [r["scenario"] for r in records] == ["machine-drift", "second-complaint", "supplier-lot-split"]
    for r in records:
        assert rr.validate(r) == []
        assert r["prepared_replies"] is False
        assert r["run_id"] == f"09/{r['scenario']}/2026-11-29/claude-fable-5-2"


def test_totals_are_the_sum_of_the_agents_and_match_the_recorded_run():
    for r in _records():
        source = rr.read_json(REPO / r["source"]["path"])
        assert r["totals"]["tokens_input"] == source["tokens"]["input"]
        assert r["totals"]["tokens_output"] == source["tokens"]["output"]
        assert r["totals"]["tool_calls"] == sum(len(a["tools"]) for a in r["agents"])
        assert r["totals"]["cost"]["eur"] == source["run"]["cost"]["eur"]


def test_answer_key_rows_become_yes_no_checks_one_for_one():
    for r in _records():
        source = rr.read_json(REPO / r["source"]["path"])
        rows = source["run"]["answer_key"]["rows"]
        from_key = [c for c in r["checks"] if c["source"] == "answer key"]
        assert len(from_key) == len(rows)
        assert [c["passed"] for c in from_key] == [row["ok"] for row in rows]
        assert all(c["layer"] == rr.LAYER_CODE for c in r["checks"])


def test_each_check_speaks_about_an_agent_that_ran_or_about_the_whole_run():
    split = [r for r in _records() if r["scenario"] == "supplier-lot-split"][0]
    about_challenger = [c["id"] for c in split["checks"] if c["agent"] == "quality-challenger"]
    assert "hand-in/challenge-against-suite-accepted" in about_challenger
    assert any(i.startswith("answer-key/the-challenger-s-alternative") for i in about_challenger)
    assert [c["agent"] for c in split["checks"] if c["id"] == "audit/chain-intact"] == [None]
    assert {x["rule"] for x in split["controls"]["refused"]} == {"PROPOSE-ONLY", "NO-LINK"}


def test_the_record_holds_no_tool_input_or_result():
    for r in _records():
        for a in r["agents"]:
            assert a["tool_calls"] > 0
            assert all(set(t) == {"turn", "tool", "failed"} for t in a["tools"])


def test_the_hash_does_not_depend_on_line_endings(tmp_path):
    unix, windows = tmp_path / "a.json", tmp_path / "b.json"
    unix.write_bytes(b'{\n "a": 1\n}\n')
    windows.write_bytes(b'{\r\n "a": 1\r\n}\r\n')
    assert rr.file_hash(unix) == rr.file_hash(windows)


def test_validate_names_what_is_wrong():
    good = _records()[0]
    assert rr.validate(good) == []
    missing = copy.deepcopy(good); del missing["totals"]
    assert rr.validate(missing) == ["record: 'totals' is missing"]
    scale = copy.deepcopy(good); scale["checks"][0]["passed"] = 4
    assert any("'passed' has the wrong type" in p for p in rr.validate(scale))
    stranger = copy.deepcopy(good); stranger["checks"][0]["agent"] = "not-in-this-run"
    assert any("did not run" in p for p in rr.validate(stranger))
    twice = copy.deepcopy(good); twice["checks"][1]["id"] = twice["checks"][0]["id"]
    assert any("used twice" in p for p in rr.validate(twice))
