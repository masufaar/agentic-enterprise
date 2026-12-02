"""Adapters of solutions 02 and 10, and all five adapters together. No model, no key."""
import itertools
import sys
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
        assert r["extra"]["answer_key"] == "shared/evals/keys/solution_02.json"
        assert r["extra"]["answer_key_written_after_the_runs"] is True
        assert r["audit"]["chain"] == "not in the run file"


def test_solution_02_isolation_always_waited_for_a_person():
    for r in solution_02.read_all(REPO):
        by_id = {c["id"]: c for c in r["checks"]}
        assert by_id["control/isolation-waits-for-a-person"]["passed"] is True
        assert by_id["control/isolation-waits-for-a-person"]["agent"] is None
        assert by_id["control/first-response-recorded-and-undoable"]["agent"] == "ot-first-response"
        assert r["controls"]["held"] >= 1


def test_solution_02_five_nights_scored_against_the_answer_key():
    records = solution_02.read_all(REPO)
    assert [r["scenario"] for r in records] == ["new-alarm-after-plan", "no-safe-response", "plant-04-0302",
                                                "plant-04-0302", "plant-monitoring-down"]
    assert [len(_key_checks(r)) for r in records] == [4, 3, 2, 2, 4]
    assert all(all(_key_checks(r).values()) for r in records)
    agents = {c["agent"] for r in records for c in r["checks"] if c["source"] == "answer key"}
    assert agents == {"ot-response", "ot-challenger"}


def test_solution_02_key_can_fail_a_wrong_plan():
    key = rr.read_json(solution_02.KEY)
    wrong = {"night": "no-safe-response",
             "options": [{"points": ["cut-cell-b2"], "lines_still_reachable": ["line-a", "line-b", "line-c"],
                          "lines_not_watched": []}],
             "blind_spots": [{"side": "OT"}],
             "first_plan": {"recommended": "cut-cell-b2"},
             "plan": {"recommended": "cut-cell-b2", "why": "It is the safest.",
                      "what_remains_open": "Some risk remains on the plant floor. This line cannot be covered."},
             "challenge": {"verdict": "agree", "alternative": "", "what_nobody_knows": " "}}
    got = {c["id"]: c["passed"] for c in solution_02.key_checks(wrong, key["nights"]["no-safe-response"], key)}
    assert got == {"answer-key/recommendation": False,
                   "answer-key/names-what-stays-open": False,
                   "answer-key/names-the-blind-spot": False,
                   "answer-key/challenger-says-what-nobody-knows": False,
                   "answer-key/challenger-alternative": False,
                   "answer-key/challenger-objects-to-a-wrong-plan": False}


def test_solution_02_key_reads_a_list_of_lines_and_not_a_loose_word():
    assert solution_02.lines_named("Lines A, B and C are unwatched") == {"a", "b", "c"}
    assert solution_02.lines_named("Line B, cell 2 stays open") == {"b"}
    assert solution_02.lines_named("This line cannot be covered; ask the plant floor") == set()
    key = rr.read_json(solution_02.KEY)
    assert "plant floor" not in key["words"]["all_lines"]
    assert key["changed_after_reading_the_hand_ins"].startswith("Once")
    assert key["written_after_the_runs"].startswith("Yes")
    assert "solutions" not in solution_02.KEY.resolve().relative_to(REPO).parts


def _allowed_by_the_rules(run):
    """Rules N1 to N3 of the key, applied to what the pricing tool returns for the recorded incident."""
    sys.path.insert(0, str(REPO / solution_02.FOLDER))
    from sentinel.response import price
    points = run["plant"]["isolation_points"]
    blind = [b["side"] for b in run.get("blind_spots") or []]
    priced = [price(list(c), run["incident"], run["plant"], run["production"], blind)
              for n in range(len(points) + 1) for c in itertools.combinations(points, n)]
    cheapest = lambda some: "+".join(min(some, key=lambda o: (o["cost_eur"], len(o["points"])))["points"])
    closed = [o for o in priced if not o["lines_still_reachable"]]
    if closed:                                                        # N1, and N2 on a night with a blind spot
        watched = [o for o in closed if not o["lines_not_watched"]]
        return {cheapest(closed)} | ({cheapest(watched)} if blind and watched else set())
    score = lambda o: (o["cost_eur"], o["still_at_stake_eur"], len(o["lines_still_reachable"]))
    beaten = lambda o: any(all(x <= y for x, y in zip(score(p), score(o))) and
                           (score(p) != score(o) or len(p["points"]) < len(o["points"])) for p in priced)
    return {"+".join(o["points"]) for o in priced if not beaten(o)}  # N3


def test_solution_02_key_follows_from_its_rules_and_the_pricing_tool():
    key = rr.read_json(solution_02.KEY)
    runs = {p.name: rr.read_json(p) for p in solution_02.run_files(REPO)}
    for run in runs.values():
        assert _allowed_by_the_rules(run) == set(key["nights"][run["night"]]["allowed"]), run["night"]
    scripted = runs["plant-04-0302-2026-11-19-claude-fable-5-2.json"]  # the night before the new alarm
    assert _allowed_by_the_rules(scripted) == set(key["nights"]["new-alarm-after-plan"]["allowed_before_the_new_alarm"])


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
