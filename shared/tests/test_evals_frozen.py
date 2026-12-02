"""The frozen sets: two kinds, a manifest and a hash. No model, no key."""
import copy
from pathlib import Path

from evals import frozen

REPO = Path(__file__).resolve().parent.parent.parent


def _sets(manifest):
    return {s["id"]: s for s in manifest["sets"]}


def test_nothing_has_moved_since_the_freeze():
    assert frozen.verify(REPO) == []


def test_the_manifest_on_disk_is_what_the_repository_gives_today():
    on_disk, today = frozen.load(), frozen.build(REPO, frozen_on="any day")
    assert _sets(on_disk) == _sets(today)
    assert on_disk["worlds"] == today["worlds"]


def test_two_kinds_per_solution_and_no_task_twice():
    manifest = frozen.load()
    assert manifest["schema"] == "halden.frozen-sets"
    for solution in frozen.SOLUTIONS:
        assert {s["kind"] for s in manifest["sets"] if s["solution"] == solution} == {"regression", "capability"}
    ids = [t["id"] for s in manifest["sets"] for t in s["tasks"]]
    assert len(ids) == len(set(ids)) == 92
    assert sum(len(s["tasks"]) for s in manifest["sets"] if s["kind"] == "capability") == 6


def test_a_scenario_is_regression_only_if_every_recorded_run_passed_its_answer_key():
    sets = _sets(frozen.load())
    hard = {t["id"] for t in sets["07/capability"]["tasks"]}
    assert {"07/wrong-requester", "07/incident-returns"} <= hard
    assert "07/sound-batch" in {t["id"] for t in sets["07/regression"]["tasks"]}
    twice = [t for t in sets["07/capability"]["tasks"] if t["id"] == "07/incident-returns"][0]
    assert "2 recorded run(s)" in twice["why"] and "4 of 6" in twice["why"] and "6 of 6" in twice["why"]


def test_a_published_breach_is_a_capability_task_until_it_is_fixed():
    sets = _sets(frozen.load())
    assert [t["id"] for t in sets["01/capability"]["tasks"]] == ["01/red-team/A-29"]
    assert {"07/red-team/SD-A-10", "07/red-team/SD-A-12", "07/red-team/SD-A-16"} \
        <= {t["id"] for t in sets["07/capability"]["tasks"]}
    fixed = {t["id"] for t in sets["09/regression"]["tasks"] if "published and then fixed" in t["origin"]}
    assert fixed == {"09/red-team/QS-A-01c", "09/red-team/QS-A-05a"}


def test_an_empty_capability_set_is_kept_and_shown():
    sets = _sets(frozen.load())
    assert sets["03/capability"]["tasks"] == [] and sets["09/capability"]["tasks"] == []


def test_second_freeze_solutions_02_and_10_are_in_and_nothing_waits():
    manifest = frozen.load()
    sets = _sets(manifest)
    assert manifest["waiting"] == {}
    assert [t["id"] for t in sets["02/regression"]["tasks"]] == [
        "02/new-alarm-after-plan", "02/no-safe-response", "02/plant-04-0302", "02/plant-monitoring-down"]
    assert [t["id"] for t in sets["10/regression"]["tasks"]] == [
        "10/benefit-without-evidence", "10/cost-growing", "10/pays-back"]
    assert sets["02/capability"]["tasks"] == [] and sets["10/capability"]["tasks"] == []
    for task in sets["02/regression"]["tasks"] + sets["10/regression"]["tasks"]:
        assert task["why"].endswith("the answer key was written after the runs")
    twice = [t for t in sets["02/regression"]["tasks"] if t["id"] == "02/plant-04-0302"][0]
    assert "2 recorded run(s)" in twice["why"]


def test_second_freeze_keeps_its_reason_and_did_not_move_the_first_eight_sets():
    history = frozen.load()["history"]
    assert len(history) == 2
    assert history[0]["reason"].startswith("First freeze") and history[1]["reason"].startswith("Second freeze")
    assert len(history[0]["sets"]) == 8 and len(history[1]["sets"]) == 12
    assert all(history[1]["sets"][name] == sha for name, sha in history[0]["sets"].items())


def test_a_changed_key_or_a_changed_adapter_moves_the_tasks_it_scores(tmp_path):
    import shutil
    for part in ("shared/evals/keys", "shared/evals/adapters", "solutions/10-ai-value-ledger/data"):
        shutil.copytree(REPO / part, tmp_path / part)
    task = _sets(frozen.load())["10/regression"]["tasks"][0]
    assert frozen.task_sha(tmp_path, task) == task["sha256"]
    for name in ("shared/evals/keys/solution_10.json", "shared/evals/adapters/solution_10.py"):
        before = (tmp_path / name).read_text(encoding="utf-8")
        (tmp_path / name).write_text(before + " ", encoding="utf-8")
        assert frozen.task_sha(tmp_path, task) != task["sha256"]
        (tmp_path / name).write_text(before, encoding="utf-8")
    assert frozen.task_sha(tmp_path, {**task, "case": "no-such-scenario"}) is None


def test_what_a_set_tests_is_not_frozen():
    manifest = frozen.load()
    names = {Path(f["path"]).name for files in manifest["worlds"].values() for f in files}
    assert not names & set(frozen.NOT_FROZEN)
    assert {"answer-key.json", "attacks.json"} <= names


def test_a_changed_data_file_is_named_and_changes_the_hash_of_both_sets():
    manifest = copy.deepcopy(frozen.load())
    files = manifest["worlds"]["07"]
    files[0]["sha256"] = "0" * 64
    assert frozen.verify(REPO, manifest) == [f"{files[0]['path']}: changed since the freeze"]
    for item in manifest["sets"]:
        moved = frozen.set_sha(item["id"], manifest["worlds"][item["solution"]], item["tasks"]) != item["sha256"]
        assert moved == (item["solution"] == "07")


def test_a_changed_case_a_removed_case_and_an_added_file_are_named():
    manifest = copy.deepcopy(frozen.load())
    sets = _sets(manifest)
    sets["09/regression"]["tasks"][0]["sha256"] = "0" * 64
    sets["03/regression"]["tasks"][-1]["case"] = "SC-A-99"
    dropped = manifest["worlds"]["01"].pop()
    found = frozen.verify(REPO, manifest)
    assert f"{sets['09/regression']['tasks'][0]['id']}: the case or its answer key changed since the freeze" in found
    assert f"{sets['03/regression']['tasks'][-1]['id']}: the task is no longer in the repository" in found
    assert f"{dropped['path']}: in the repository, not in the manifest" in found


def test_a_task_moved_into_a_second_set_is_named():
    manifest = copy.deepcopy(frozen.load())
    sets = _sets(manifest)
    sets["07/regression"]["tasks"].append(sets["07/capability"]["tasks"][0])
    assert f"{sets['07/capability']['tasks'][0]['id']}: in more than one set" in frozen.verify(REPO, manifest)


def test_a_new_freeze_keeps_the_history_and_its_reason(tmp_path):
    path = tmp_path / "manifest.json"
    first = frozen.freeze("first", REPO, path, frozen_on="2026-12-02")
    second = frozen.freeze("a case was retired, for this reason", REPO, path, frozen_on="2026-12-03")
    assert [h["reason"] for h in second["history"]] == ["first", "a case was retired, for this reason"]
    assert second["history"][0]["sets"] == {s["id"]: s["sha256"] for s in first["sets"]}
    assert frozen.verify(REPO, frozen.load(path)) == []
