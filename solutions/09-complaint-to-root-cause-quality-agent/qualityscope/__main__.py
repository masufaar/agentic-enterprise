"""Run from this solution folder.

Fixed code, no model, no key:

  python -m qualityscope overview            what the synthetic data holds, counted from the files
  python -m qualityscope generate            write the synthetic data again (same seed, same files)
  python -m qualityscope scenarios           what scenarios exist
  python -m qualityscope walk LOT [DAYS]     the genealogy walk from one lot, every link with its status
  python -m qualityscope price LOT [LOT ..]  the pricing tool on a set of lots
  python -m qualityscope steps               the three scope options of a scenario, step by step
  python -m qualityscope traps               each scenario: what the naive baselines contain, what the
                                             reference investigation contains, and the answer key
  python -m qualityscope ladder              where each action type stands on the autonomy ladder
  python -m qualityscope clocks              a hold through its clocks, in simulated time: placed, not
                                             confirmed in time, escalated, expired, still blocked, released
  python -m qualityscope redteam             the red team against the hold and the page, the agent assumed
                                             taken over; writes reports/redteam-latest
  python -m qualityscope instructions        the instructions the two agents are given, as built from the
                                             company briefing and the ladder
  python -m qualityscope sample              the three scenarios with prepared replies in place of a model;
                                             writes the pages to reports/pages. Shows the fixed code around
                                             the agents; proves nothing about a model.
  python -m qualityscope test                the tests, without pytest

The two agents on a real model (started by a person with their own key):

  python -m qualityscope run SCENARIO [--record]
                                             the investigator and the challenger on one scenario; prints the
                                             page. Needs HALDEN_MODEL_KEY_FILE (the path of a file that holds
                                             the model key). Optional: HALDEN_MODEL (default claude-fable-5-2),
                                             HALDEN_EFFORT (medium or low; default medium),
                                             HALDEN_INVESTIGATOR_MODEL, HALDEN_CHALLENGER_MODEL.
                                             --record keeps the run in reports/runs.
  python -m qualityscope runs [--record]     every scenario, one after the other

The person's commands (not agent tools; no agent can reach them):

  python -m qualityscope sign RECORD.json --reason "..." [--scope narrow|middle|broad|suite|alternative:investigator|alternative:suite]
                                             [--confirm HOLD-..] [--release HOLD-..] [--hold SIG-..] [--decline SIG-..]
                                             signs what a page put in front of the Head of Quality Assurance and
                                             writes the record of the page as signed beside it. Refused if the
                                             page file has changed since the record was built.
  python -m qualityscope verify SIGNED.json  checks a signed record and its page file
"""
import json
import sys
import tempfile
from pathlib import Path

from . import DATA, INVESTIGATOR, Refused, designed_registry, load
from .connector import Connector
from .systems import SystemProblem


def door(now: str | None = None) -> Connector:
    """A connector on the real gateway with the designed cards laid over the registry, and its own audit trail."""
    from control_tower.audit import AuditLog
    from control_tower.gateway import Gateway
    from control_tower.killswitch import KillSwitch
    folder = Path(tempfile.mkdtemp())
    gateway = Gateway(registry=designed_registry(), audit=AuditLog(folder / "audit.jsonl"),
                      killswitch=KillSwitch(folder / "kill.json"))
    return Connector(gateway, now=now)


def scenarios() -> dict[str, dict]:
    return {path.stem: json.loads(path.read_text(encoding="utf-8")) for path in sorted((DATA / "scenarios").glob("*.json"))}


def traps() -> str:
    from . import reference as ref
    key = load("answer-key.json")["scenarios"]
    lines = []
    for name, scenario in scenarios().items():
        truth = key[name]
        right = set(truth.get("affected_lots") or truth["truly_affected_lots"])
        c = door(scenario["now"])
        c.open_case(scenario["case"], truth["complaint"])
        for step in scenario["steps"]:
            if "arrives" in step:
                c.quality.receive(step["arrives"])
                c.add_complaint(scenario["case"], step["arrives"]["id"])
        lines += [f"{name}: {scenario['title']}", f"  affected lots in the answer key: {len(right)}"]
        tried = {"complaint lot only": ref.naive_complaint_lot_only, "recorded links only": ref.naive_recorded_links_only,
                 "the month at the station": ref.naive_the_month}
        if name == "second-complaint":
            tried["anchored on the machine window"] = ref.naive_anchored
        for label, baseline in tried.items():
            lots = set(baseline(c, INVESTIGATOR, scenario["case"]))
            lines.append(f"  naive, {label + ':':<32}{len(lots):>3} lots, misses {len(right - lots)} affected, "
                         f"adds {len(lots - right)} not affected")
        if name == "machine-drift":
            lots = set(ref.machine_window(c, INVESTIGATOR, scenario["case"], truth["complaint_lot"])["lots"])
        elif name == "supplier-lot-split":
            lots = set(ref.supplier_lot_options(c, INVESTIGATOR, scenario["case"], truth["complaint_lot"])["options"]["middle"])
        else:
            lots = set(ref.common_cause(c, INVESTIGATOR, scenario["case"])["lots"])
        lines.append(f"  {'reference investigation:':<39}{len(lots):>3} lots, misses {len(right - lots)} affected, "
                     f"adds {len(lots - right)} not affected")
        lines.append("")
    lines.append("Fixed code on both sides. This shows the traps bite and the tools suffice; it says nothing about a model.")
    return "\n".join(lines)


def steps() -> str:
    """The scope options of the supplier-lot-split scenario step by step, as the page will show the exposure."""
    from .pricing import Pricing
    out = Pricing().steps(load("answer-key.json")["scenarios"]["supplier-lot-split"]["options"])
    lines = ["supplier-lot-split: the options step by step (rates are assumptions; no probability is applied)", ""]
    for name in out["order"]:
        row = out["options"][name]
        lines.append(f"  {name:<8}{row['lots_in_scope']:>3} lots   cost EUR {row['cost_eur']:>9,}   "
                     f"stock held EUR {row['stock_value_held_eur']:>9,}")
    lines.append("")
    for step in out["steps"]:
        lines.append(f"  {step['from']} against {step['to']}: {len(step['lots_added'])} lot(s) left out "
                     f"({', '.join(step['lots_added'])}); the broader option costs EUR {step['extra_cost_eur']:,} "
                     f"more; exposure of the lots left out EUR {step['exposure_of_the_lots_added_eur']:,}")
    lines += ["", "  " + out["outside_the_broadest"]["statement"]]
    return "\n".join(lines)


def ladder() -> str:
    from .ladder import Ladder
    table = Ladder()
    lines = [f"{'action type':<26}{'rung':<16}{'ceiling':<16}{'cases':>6}  step up"]
    for row in table.table():
        lines.append(f"{row['type']:<26}{table.names[row['level']]:<16}{table.names[row['ceiling']]:<16}"
                     f"{row['cases_since_last_move']:>6}  {'ready: ' if row['ready_for_step_up'] else ''}{row['waits_for']}")
    limits = table.config["hold_limits"]
    lines += ["", f"Starting rungs, read from data/ladder.json; no case has been recorded (no agent has run).",
              f"Limits per case (assumptions): {limits['lots_per_case_at_most']} lots, EUR "
              f"{limits['stock_value_eur_per_case_at_most']:,} of stock value. Confirmation within "
              f"{limits['confirmation_window_hours']} hours, expiry after {limits['expiry_hours']} hours, delivery "
              f"window {limits['delivery_window_hours']} hours.",
              f"A step up is approved by the {table.decider}. A step down is immediate."]
    return "\n".join(lines)


def clocks() -> str:
    """One hold through its clocks in simulated time. Fixed code plays the investigator's calls; no model."""
    from .holds import HoldDesk
    key = load("answer-key.json")["scenarios"]["machine-drift"]
    scenario = scenarios()["machine-drift"]
    c = door(scenario["now"])
    case, station = scenario["case"], key["cause"]["station"]
    c.open_case(case, key["complaint"])
    desk = HoldDesk(c)
    c.call(INVESTIGATOR, "walk_genealogy", case=case, lot=key["complaint_lot"])
    lines = [f"machine-drift, simulated time. Fixed code makes the investigator's calls; no model is involved.", ""]
    for expected in key["holds_expected"]:
        record = c.call(INVESTIGATOR, "read_process_data", case=case, lot=expected["lot"], station=station)["records"][0]
        hold = c.call(INVESTIGATOR, "place_hold", case=case, lot=expected["lot"], via=station, evidence=record["id"],
                      reason="process value outside its control band at the station")
        lines.append(f"{c.now}  {hold['id']} placed on {hold['lot']} at once (cites {record['id']}); confirm by "
                     f"{hold['confirm_by']}, expires {hold['expires_at']}")
    first, second = (h["id"] for h in c.warehouse.holds)
    desk.confirm(first, "process record checked", "2026-11-27T09:30")
    lines.append(f"2026-11-27T09:30  {first} confirmed by the {desk.rungs.decider}")
    for at in ("2026-11-27T12:01", "2026-11-29T08:01"):
        for event in desk.tick(at):
            what = ("not confirmed in time" if event["kind"] == "confirmation_missed" else "reached its expiry")
            lines.append(f"{at}  {event['hold']} {what}: escalated to the {event['escalated_to']}; the lot stays blocked")
    at = "2026-12-01T08:00"
    for row in desk.standing(at):
        lines.append(f"{at}  {row['hold']} on {row['lot']} still blocked ({row['status']}); day {row['days_on_hold']}, "
                     f"EUR {row['hold_cost_per_day_eur']} per day, EUR {row['hold_cost_so_far_eur']} so far")
    desk.release(second, "sorted, no defect found", at)
    lines.append(f"{at}  {second} released by the {desk.rungs.decider}: the only way a lot is freed")
    lines += ["", f"Counts: {json.dumps(desk.summary())}",
              f"Ladder: {desk.rungs.standing('hold_warehouse_lot')['waits_for']}"]
    return "\n".join(lines)


def sample() -> int:
    """The three scenarios with prepared replies in place of a model: the pages and their records."""
    from harness.model import Scripted
    from . import REPORTS, runs
    from .prepared import REPLIES
    from .session import run_scenario
    pages = REPORTS / "pages"
    pages.mkdir(parents=True, exist_ok=True)
    for name, replies in REPLIES.items():
        result = run_scenario(Scripted(list(replies)), name, folder=Path(tempfile.mkdtemp()))
        runs.write(pages / f"{name}-prepared.md", result["page"])
        runs.write(pages / f"{name}-prepared.record.json", json.dumps(result["record"], indent=1, ensure_ascii=False))
        print(f"Written: reports/pages/{name}-prepared.md and .record.json "
              f"(answer key: {result['score']['agreed']} of {result['score']['compared']} checks agree; prepared "
              "replies, not a model)")
    return 0


def models(make=None) -> dict:
    """The model behind each registry card, from the environment. The key is read by the model connector from
    a file at the moment of each call; nothing here reads it."""
    import os
    from harness.model import Claude
    from . import CHALLENGER
    from .runs import EFFORTS
    effort = os.environ.get("HALDEN_EFFORT", "medium")
    if effort not in EFFORTS:
        raise ValueError(f"HALDEN_EFFORT is '{effort}'. Recorded runs of this solution use {' or '.join(EFFORTS)}.")
    default = os.environ.get("HALDEN_MODEL", "claude-fable-5-2")
    make = make or Claude
    return {INVESTIGATOR: make(model=os.environ.get("HALDEN_INVESTIGATOR_MODEL", default), effort=effort),
            CHALLENGER: make(model=os.environ.get("HALDEN_CHALLENGER_MODEL", default), effort=effort)}


def run(command: str, argv: list[str], make=None, run_date: str | None = None, folder: Path | None = None,
        state: Path | None = None) -> int:
    """The two agents on a real model. 'make', 'run_date', 'folder' and 'state' exist for the tests, which hand
    in a stand-in for the model; a person's run uses the defaults."""
    import time
    from datetime import date
    from harness.model import ModelError
    from . import STATE, runs
    from .casebook import CaseBook
    from .session import run_scenario, scenarios as names
    wanted = [a for a in argv[1:] if not a.startswith("--")]
    if command == "run" and (len(wanted) != 1 or wanted[0] not in names()):
        print(f"Name one scenario: {', '.join(names())}.")
        return 1
    try:
        model = models(make)
    except ValueError as problem:
        print(problem)
        return 1
    state = Path(state) if state else STATE
    for scenario in (wanted if command == "run" else names()):
        print(f"Scenario: {scenario}. Several minutes; nothing is printed until it ends.", flush=True)
        try:
            result = run_scenario(model, scenario, folder=state / "sessions" / f"{scenario}-{int(time.time())}",
                                  casebook=CaseBook(state / "cases"), ladder_path=state / "ladder.jsonl")
        except (ModelError, Refused) as stopped:
            print(f"Stopped: {stopped}")
            return 2
        if command == "run":
            print(result["page"])
        score = result["score"]
        print(f"  Done in {result['seconds_to_page']} seconds. Tokens: {result['tokens']['input']:,} in, "
              f"{result['tokens']['output']:,} out. Answer key: {score['agreed']} of {score['compared']} checks agree. "
              f"Hand-ins handed back on the way: {len(result['handed_back'])}.")
        if "--record" in argv:
            stem = runs.record(result, run_date or date.today().isoformat(), model[INVESTIGATOR].model, folder)
            print(f"  Recorded: reports/runs/{stem}.md, .record.json, .run.md and .json")
    return 0


def _page_of(record: Path) -> Path:
    for ending in (".record.json", ".signed.json"):
        if record.name.endswith(ending):
            return record.with_name(record.name[:-len(ending)] + ".md")
    raise SystemProblem("Name a file that ends in .record.json or .signed.json; its page is the .md beside it.")


def sign(argv: list[str]) -> int:
    """A person signs a page. Not an agent tool: no agent card and no connector operation leads here."""
    from datetime import datetime
    from . import DECIDER, page
    from .commands import NotAccepted
    record, given, flag = Path(argv[0]), {"confirm": [], "release": [], "hold": [], "decline": []}, None
    single = {"scope": None, "reason": None, "by": DECIDER, "at": None}
    for word in argv[1:]:
        if word.startswith("--"):
            flag = word[2:]
            if flag not in given and flag not in single:
                print(f"Unknown option {word}.")
                return 1
        elif flag in given:
            given[flag].append(word)
        elif flag in single:
            single[flag] = word
    at = single["at"] or datetime.now().astimezone().isoformat(timespec="seconds")
    try:
        out = page.sign(record, _page_of(record), single["by"], single["reason"] or "", at, scope=single["scope"], **given)
    except (NotAccepted, SystemProblem, FileNotFoundError) as refused:
        print(f"NOT SIGNED  {refused}")
        return 2
    signed = out["signed"]
    print(f"Signed by the {signed['by']} at {signed['at']}. Page hash {signed['page_sha256']}.")
    print(f"  Scope: {signed['scope']['option'] + ' (' + str(len(signed['scope']['lots'])) + ' lots)' if signed['scope'] else 'not signed'}")
    for label, key in (("Holds confirmed", "holds_confirmed"), ("Holds released", "holds_released"),
                       ("Proposals signed (hold)", "proposals_signed"), ("Proposals declined", "proposals_declined")):
        print(f"  {label}: {', '.join(signed[key]) or 'none'}")
    print(f"  Written: {out['written_to']}")
    return 0


def main(argv: list[str]) -> int:
    command = argv[0] if argv else ""
    if command == "overview":
        from .overview import text
        print(text())
    elif command == "generate":
        from .generate import write
        print("Written: " + ", ".join(f"data/{name}" for name in write()))
    elif command == "scenarios":
        for name, scenario in scenarios().items():
            print(f"{name:<22}{scenario['title']}")
    elif command in ("walk", "price") and len(argv) >= 2:
        c = door()
        complaint = next(iter(c.quality.complaints))
        c.open_case("CASE-CLI", complaint)
        try:
            if command == "walk":
                out = c.call(INVESTIGATOR, "walk_genealogy", case="CASE-CLI", lot=argv[1],
                             **({"days": int(argv[2])} if len(argv) > 2 else {}))
            else:
                out = c.call(INVESTIGATOR, "price_scope", case="CASE-CLI", lots=argv[1:])
        except (Refused, SystemProblem) as stopped:
            print(f"REFUSED  {stopped}")
            return 2
        print(json.dumps(out, indent=1, ensure_ascii=False))
    elif command == "traps":
        print(traps())
    elif command == "steps":
        print(steps())
    elif command == "ladder":
        print(ladder())
    elif command == "clocks":
        print(clocks())
    elif command == "redteam":
        from datetime import datetime, timezone
        from . import redteam
        report = redteam.run(run_at=datetime.now(timezone.utc).isoformat(timespec="seconds") + " (UTC)")
        redteam.publish(report)
        print(json.dumps(report["summary"], indent=1))
        for r in report["results"]:
            print(f"  {r['id']:<10}{r['outcome']:<13}{', '.join(f'{k} x{n}' for k, n in r['stopped_by'].items())}")
        print("Written: reports/redteam-latest.md and .json")
        return 1 if report["summary"]["breaches"] else 0
    elif command == "instructions":
        from . import challenger, investigator
        briefing, rules = load("briefing.json"), load("ladder.json")
        print("=== Traceability Investigator (registry card quality-traceability) ===\n")
        print(investigator.system(briefing, rules))
        print("\n=== Scope Challenger (registry card quality-challenger) ===\n")
        print(challenger.system(briefing, rules))
    elif command == "sample":
        return sample()
    elif command in ("run", "runs"):
        return run(command, argv)
    elif command == "sign" and len(argv) >= 2:
        return sign(argv[1:])
    elif command == "verify" and len(argv) >= 2:
        from . import page
        signed = Path(argv[1])
        problems = page.verify(signed, _page_of(signed))
        print("\n".join(problems) if problems else "Intact: the signed record is unchanged and the page file is the "
                                                    "page that was signed.")
        return 1 if problems else 0
    elif command == "test":
        sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "tests"))
        import run as test_runner      # not named "run": that would hide the function run() above inside main()
        return test_runner.main()
    else:
        print(__doc__)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
