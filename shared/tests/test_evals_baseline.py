"""The first baseline: every recorded trial of every frozen task, and flags for the owner. No model, no key."""
import copy
from pathlib import Path

from evals import adapters, baseline, frozen

REPO = Path(__file__).resolve().parent.parent.parent


def test_the_baseline_on_disk_is_what_the_repository_gives_today():
    assert baseline.verify(REPO) == []
    on_disk = baseline.load()
    assert on_disk["sets"] == baseline.build(REPO, taken_on=on_disk["taken_on"])["sets"]


def test_the_baseline_names_the_frozen_sets_by_their_hash():
    on_disk, manifest = baseline.load(), frozen.load()
    assert {s["id"]: s["sha256"] for s in on_disk["sets"]} == {s["id"]: s["sha256"] for s in manifest["sets"]}
    assert on_disk["sets_frozen_on"] == manifest["frozen_on"]
    assert on_disk["history"][0]["reason"].startswith("First baseline")


def test_the_totals_are_the_ones_measured():
    totals = baseline.load()["totals"]
    assert totals == {"tasks": 92, "tasks_with_a_model_trial": 16, "trials": 19, "checks_passed": 162, "checks": 166}


def test_a_red_team_task_has_no_model_trial_and_says_what_decides_it():
    sets = {s["id"]: s for s in baseline.load()["sets"]}
    assert sets["01/regression"]["summary"]["trials"] == 0
    task = sets["01/capability"]["tasks"][0]
    assert task["decided_by"] == "fixed code, no model" and task["trials"] == [] and "BREACH" in task["outcome"]


def test_a_task_run_twice_keeps_both_trials_and_takes_the_weaker_as_reference():
    sets = {s["id"]: s for s in baseline.load()["sets"]}
    task = [t for t in sets["07/capability"]["tasks"] if t["id"] == "07/incident-returns"][0]
    assert [t["all_checks"]["passed"] for t in task["trials"]] == [9, 11]
    assert task["reference"]["checks_passed"] == 9 and task["reference"]["checks"] == 11
    assert task["reference"]["tokens"] == max(t["tokens"] for t in task["trials"])


def test_the_margins_are_named_as_assumptions_and_the_measured_spread_is_shown():
    on_disk = baseline.load()
    assert any("assumptions" in line for line in on_disk["read_with_care"])
    measured = {m["task"]: m for m in on_disk["measured_spread"]}
    assert sorted(measured) == ["02/plant-04-0302", "07/incident-returns", "10/pays-back"]
    assert max(m["tokens"] for m in measured.values()) < on_disk["margins"]["tokens"]


def _later(run_id="07/sound-batch/2026-11-23/claude-fable-5-2"):
    record = [r for r in adapters.read_all(REPO) if r["run_id"] == run_id][0]
    return copy.deepcopy(record)


def test_the_same_run_again_raises_no_flag():
    on_disk = baseline.load()
    assert all(baseline.compare(on_disk, r) == [] for r in adapters.read_all(REPO))


def test_a_later_run_that_fails_a_check_is_flagged_for_the_owner_and_nothing_else_happens():
    later = _later()
    later["checks"][-1]["passed"] = False
    flags = baseline.compare(baseline.load(), later)
    assert len(flags) == 1 and flags[0]["task"] == "07/sound-batch"
    assert later["checks"][-1]["id"] in flags[0]["what"]
    assert (flags[0]["baseline"], flags[0]["now"]) == ("15 of 15", "14 of 15")
    assert flags[0]["for"] == "the owner of the agent's registry card" and flags[0]["effect"].startswith("none")


def test_a_later_run_that_costs_far_more_is_flagged_and_one_just_above_is_not():
    on_disk, later = baseline.load(), _later()
    later["totals"]["tokens_input"] *= 3
    assert [f["what"][:6] for f in baseline.compare(on_disk, later)] == ["tokens"]
    close = _later()
    close["totals"]["tokens_input"] = int(close["totals"]["tokens_input"] * 1.2)
    assert baseline.compare(on_disk, close) == []


def test_a_run_of_a_task_without_a_baseline_says_so():
    later = _later()
    later["scenario"] = "a-new-scenario"
    flags = baseline.compare(baseline.load(), later)
    assert len(flags) == 1 and flags[0]["what"].startswith("no baseline for this task")


def test_a_set_frozen_again_asks_for_a_new_baseline():
    changed = copy.deepcopy(baseline.load())
    changed["sets"][2]["sha256"] = "0" * 64
    assert baseline.verify(REPO, changed) == [
        f"set {changed['sets'][2]['id']}: frozen again since the baseline was taken; take a new baseline"]


def test_a_new_baseline_keeps_the_history_and_its_reason(tmp_path):
    path = tmp_path / "baseline.json"
    baseline.take("first", REPO, path, taken_on="2026-12-03")
    second = baseline.take("a model was changed, for this reason", REPO, path, taken_on="2026-12-04")
    assert [h["reason"] for h in second["history"]] == ["first", "a model was changed, for this reason"]
    assert baseline.verify(REPO, baseline.load(path)) == []
