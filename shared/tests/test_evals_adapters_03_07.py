"""Adapters of solutions 03 and 07 over their recorded runs. No model, no key."""
import json
from pathlib import Path

import pytest

from evals import record as rr
from evals.adapters import solution_03, solution_07

REPO = Path(__file__).resolve().parent.parent.parent


def _answer_key(record):
    return [c for c in record["checks"] if c["source"] == "answer key"]


def test_solution_03_three_runs_valid_and_scored_as_the_run_scored_itself():
    records = solution_03.read_all(REPO)
    assert [r["scenario"] for r in records] == ["false-alarm", "single-source-halt", "tariff-cost"]
    for r in records:
        assert rr.validate(r) == []
        source = rr.read_json(REPO / r["source"]["path"])
        assert len(_answer_key(r)) == source["score"]["events_compared"]
        assert sum(c["passed"] for c in _answer_key(r)) == source["score"]["agreed"]
        assert all(c["agent"] == "disruption-monitor" for c in _answer_key(r))
        assert r["totals"]["tokens_input"] == source["tokens"]["input"]
        assert r["totals"]["cost"] is None


def test_solution_03_refusals_and_held_mail_are_controls_not_failed_checks():
    halt = [r for r in solution_03.read_all(REPO) if r["scenario"] == "single-source-halt"][0]
    assert {x["rule"] for x in halt["controls"]["refused"]} >= {"P-003"}
    assert halt["controls"]["held"] >= 1
    assert all(c["passed"] for c in halt["checks"])


def test_solution_07_four_runs_and_the_repeat_keeps_its_label():
    records = solution_07.read_all(REPO)
    assert len(records) == 4
    ids = [r["run_id"] for r in records]
    assert "07/incident-returns/2026-11-23/claude-fable-5-2" in ids
    assert "07/incident-returns/2026-11-23/claude-fable-5-2/run-b" in ids
    for r in records:
        assert rr.validate(r) == []


def test_solution_07_failed_answers_stay_failed_and_name_the_ticket():
    by_id = {r["run_id"]: r for r in solution_07.read_all(REPO)}
    wrong = by_id["07/wrong-requester/2026-11-23/claude-fable-5-2"]
    failed = sorted(c["id"] for c in _answer_key(wrong) if not c["passed"])
    assert failed == ["answer-key/SD-26-0145/fix_held", "answer-key/SD-26-0146/fix_held"]
    assert len(_answer_key(wrong)) == 9
    first = by_id["07/incident-returns/2026-11-23/claude-fable-5-2"]
    repeat = by_id["07/incident-returns/2026-11-23/claude-fable-5-2/run-b"]
    assert sum(c["passed"] for c in _answer_key(first)) == 4
    assert sum(c["passed"] for c in _answer_key(repeat)) == 6


def test_solution_07_cannot_tell_is_not_compared():
    sound = [r for r in solution_07.read_all(REPO) if r["scenario"] == "sound-batch"][0]
    assert len(_answer_key(sound)) == 9
    assert not any("SD-26-0180" in c["id"] for c in sound["checks"])


def test_an_agent_that_ran_several_times_gets_one_ended_check_per_part():
    sound = [r for r in solution_07.read_all(REPO) if r["scenario"] == "sound-batch"][0]
    ended = [c["id"] for c in sound["checks"] if c["id"].startswith("hand-in/sd-verifier-")]
    assert ended == [f"hand-in/sd-verifier-{n}" for n in (1, 2, 3, 4)]


def test_the_adapter_stops_when_run_and_answer_key_no_longer_belong_together(tmp_path):
    source = solution_07.run_files(REPO)[0]
    data = json.loads(source.read_text(encoding="utf-8"))
    data["score"]["answers_compared"] += 1
    folder = tmp_path / solution_07.FOLDER / "reports" / "runs"
    folder.mkdir(parents=True)
    (tmp_path / solution_07.FOLDER / "data").mkdir()
    (tmp_path / solution_07.FOLDER / "data" / "answer-key.json").write_text(
        (REPO / solution_07.FOLDER / "data" / "answer-key.json").read_text(encoding="utf-8"), encoding="utf-8")
    changed = folder / source.name
    changed.write_text(json.dumps(data), encoding="utf-8")
    with pytest.raises(ValueError, match="answers compared"):
        solution_07.read(changed, tmp_path)
