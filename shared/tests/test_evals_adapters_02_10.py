"""Adapters of solutions 02 and 10, and all five adapters together. No model, no key."""
from pathlib import Path

from evals import adapters
from evals import record as rr
from evals.adapters import solution_02, solution_10

REPO = Path(__file__).resolve().parent.parent.parent


def test_solution_02_five_nights_valid_also_the_older_file_shape():
    records = solution_02.read_all(REPO)
    assert len(records) == 5
    assert sum(r["scenario"] == "plant-04-0302" for r in records) == 2
    for r in records:
        assert rr.validate(r) == []
        assert r["extra"]["answer_key"] == "none in the run file"
        assert r["audit"]["chain"] == "not in the run file"


def test_solution_02_isolation_always_waited_for_a_person():
    for r in solution_02.read_all(REPO):
        by_id = {c["id"]: c for c in r["checks"]}
        assert by_id["control/isolation-waits-for-a-person"]["passed"] is True
        assert by_id["control/isolation-waits-for-a-person"]["agent"] is None
        assert by_id["control/first-response-recorded-and-undoable"]["agent"] == "ot-first-response"
        assert r["controls"]["held"] >= 1


def test_solution_02_does_not_judge_the_plan():
    night = [r for r in solution_02.read_all(REPO) if r["scenario"] == "no-safe-response"][0]
    assert night["extra"]["challenger_verdict"] == "object"
    assert all(c["passed"] for c in night["checks"])
    assert not any(c["source"] == "answer key" for c in night["checks"])


def _key_checks(record):
    return {c["id"]: c["passed"] for c in record["checks"] if c["source"] == "answer key"}


def test_solution_10_four_runs_scored_against_the_answer_key():
    records = solution_10.read_all(REPO)
    assert len(records) == 4
    for r in records:
        assert rr.validate(r) == []
        assert r["extra"]["answer_key"] == "shared/evals/keys/solution_10.json"
        assert r["extra"]["answer_key_written_after_the_runs"] is True
        assert all(c["agent"] == "value-ledger" for c in r["checks"])
        source = rr.read_json(REPO / r["source"]["path"])
        assert r["totals"]["tokens_input"] == source["tokens"]["input"]
    assert [len(_key_checks(r)) for r in records] == [6, 6, 5, 5]
    assert all(all(_key_checks(r).values()) for r in records)


def test_solution_10_key_takes_no_position_where_two_analysts_can_differ():
    key = rr.read_json(solution_10.KEY)
    assert key["scenarios"]["pays-back"]["measure_first"] is None
    assert key["written_after_the_runs"].startswith("Yes")
    assert "changed_after_reading_the_hand_ins" in key


def test_solution_10_key_can_fail_a_wrong_note():
    key = rr.read_json(solution_10.KEY)
    expected = key["scenarios"]["benefit-without-evidence"]
    wrong = {"verdicts": [{"agent": "quality-traceability", "verdict": "stop"},
                          {"agent": "sd-resolution", "verdict": "build the evidence"},
                          {"agent": "ot-response", "verdict": "fund"}],
             "for_the_board": "Two agents pay back.",
             "what_to_measure_first": "The service desk first. Then the quality agent.",
             "what_nobody_knows": " "}
    got = {c["id"]: c["passed"] for c in solution_10.key_checks(wrong, expected, key)}
    assert got == {"answer-key/verdict/quality-traceability": False,
                   "answer-key/verdict/sd-resolution": False,
                   "answer-key/verdict/ot-response": True,
                   "answer-key/measure-first": False,
                   "answer-key/what-nobody-knows": False,
                   "answer-key/board-names-the-subject": False}


def test_solution_10_key_is_outside_every_solution_folder():
    assert "solutions" not in solution_10.KEY.resolve().relative_to(REPO).parts


def test_all_adapters_together_nineteen_runs_with_unique_ids():
    records = adapters.read_all(REPO)
    assert len(records) == 19
    assert len({r["run_id"] for r in records}) == 19
    assert sorted({r["solution"] for r in records}) == ["02", "03", "07", "09", "10"]
    assert all(rr.validate(r) == [] for r in records)
    assert all(r["prepared_replies"] is False for r in records)
