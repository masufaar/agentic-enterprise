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


def test_solution_10_four_runs_with_the_one_check_the_file_supports():
    records = solution_10.read_all(REPO)
    assert len(records) == 4
    for r in records:
        assert rr.validate(r) == []
        assert [c["id"] for c in r["checks"]] == ["hand-in/value-ledger-1"]
        source = rr.read_json(REPO / r["source"]["path"])
        assert r["totals"]["tokens_input"] == source["tokens"]["input"]


def test_all_adapters_together_nineteen_runs_with_unique_ids():
    records = adapters.read_all(REPO)
    assert len(records) == 19
    assert len({r["run_id"] for r in records}) == 19
    assert sorted({r["solution"] for r in records}) == ["02", "03", "07", "09", "10"]
    assert all(rr.validate(r) == [] for r in records)
    assert all(r["prepared_replies"] is False for r in records)
