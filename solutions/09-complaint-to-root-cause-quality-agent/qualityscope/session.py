"""One session, from a scenario file to the page for the Head of Quality Assurance.

A scenario is a short list of steps on the synthetic data:

  investigate          the Traceability Investigator takes up a complaint: it plans its
                       queries, places the holds the gate allows and hands in a scope
                       proposal. Fixed code opens the case; no agent can.
  arrives              a second complaint arrives while the investigator works. The
                       session delivers it inside the loop: the judgement the agent has
                       reached is recorded, the clock moves, and the agent is told. It
                       then hands in again and says what changed and why.
  challenge            the Scope Challenger argues against one proposal: the
                       investigator's, or the one of the quality suite's own agent.
  read_suite_proposal  fixed code takes the suite agent's proposal for the page. It is
                       data from another proposer and gets the same checks.
  page                 the clocks run to the time of the page, fixed code builds the page
                       and its record, compares the result with the answer key (which no
                       agent was shown) and writes the case into the case book.

Every session starts from the systems as the data files show them, with its own
audit trail. The ladder's record is a file: handed in, it survives the session.
Nothing here reads the wall clock for a decision; time is the scenario's.
"""
import json
import time
from pathlib import Path

from control_tower.audit import AuditLog
from control_tower.gateway import Gateway
from control_tower.killswitch import KillSwitch
from harness.loop import run_agent

from . import CHALLENGER, DATA, DECIDER, INFERRED, INVESTIGATOR, MISSING, STATE, VERIFIED, designed_registry, load
from . import challenger, checks, investigator
from . import page as page_module
from .casebook import CaseBook, check_first
from .connector import Connector
from .holds import HoldDesk
from .ladder import Ladder

DEFAULT_SCENARIO = "machine-drift"
TURNS = {INVESTIGATOR: 30, CHALLENGER: 20}


def load_scenario(name: str) -> dict:
    return json.loads((DATA / "scenarios" / f"{name}.json").read_text(encoding="utf-8"))


def scenarios() -> list[str]:
    return sorted(p.stem for p in (DATA / "scenarios").glob("*.json"))


class Session:
    def __init__(self, name: str, folder: Path, gateway: Gateway | None = None, briefing: dict | None = None,
                 ladder_config: dict | None = None, rates: dict | None = None, casebook: CaseBook | None = None,
                 ladder_path: Path | None = None):
        self.name, self.scenario = name, load_scenario(name)
        self.folder = Path(folder)
        self.folder.mkdir(parents=True, exist_ok=True)
        self.gateway = gateway or Gateway(registry=designed_registry(), audit=AuditLog(self.folder / "audit.jsonl"),
                                          killswitch=KillSwitch(self.folder / "kill.json"))
        self.briefing = briefing if briefing is not None else load("briefing.json")
        self.ladder_config = ladder_config if ladder_config is not None else load("ladder.json")
        # the company's own record of the ladder: a file, so that checked cases survive a run
        self.rungs = Ladder(config=self.ladder_config, path=ladder_path or self.folder / "ladder.jsonl",
                            audit=self.gateway.audit)
        self.door = Connector(self.gateway, briefing=self.briefing, ladder=self.ladder_config, rates=rates,
                              now=self.scenario["now"], rungs=self.rungs)
        self.desk = HoldDesk(self.door)
        self.casebook = casebook if casebook is not None else CaseBook(self.folder / "cases")
        self.case_id = self.scenario["case"]
        self.runs: list[dict] = []
        self.log: list[dict] = []
        self.hand_in = None
        self.first_judgement = None
        self.challenges: list[dict] = []
        self.suite = None
        self.tasks: dict[str, str] = {}
        self.arrived: list[dict] = []
        self.refused_holds: list[dict] = []

    # -- the steps ---------------------------------------------------------------------------------
    def _arrive(self, step: dict) -> str:
        """A complaint arrives: the quality system receives it, the case takes it up, the clock moves."""
        complaint = step["arrives"]
        self.door.quality.receive(dict(complaint))
        self.door.add_complaint(self.case_id, complaint["id"])
        self.door.now = step["at"]
        raised = self.desk.tick(step["at"])
        self.arrived.append({"complaint": complaint["id"], "at": step["at"], "escalations_raised": len(raised)})
        self.log.append({"step": "arrives", "complaint": complaint["id"], "at": step["at"]})
        return (f"Held back, not refused: the situation has changed, and your judgement so far has been recorded. At "
                f"{step['at']} a second complaint arrived in this case: {complaint['id']} from customer "
                f"{complaint['customer']}, product {complaint['product']}, delivery {complaint['delivery']}, lot "
                f"{complaint['lot']}. Read it with read_complaint, walk the genealogy from its lot, reconsider the "
                "cause, the scope and the holds, and hand in again. State in 'what_changed' what changed and why.")

    def investigate(self, model, complaint_id: str, arrival: dict | None = None) -> dict:
        self.door.open_case(self.case_id, complaint_id)
        standing = self.scenario.get("standing")
        if standing:      # where the scenario says the investigation stands, set through the same gate
            self.desk.set_standing(self.case_id, standing, INVESTIGATOR)
        bench = investigator.Bench(self.door, self.desk, self.briefing, self.case_id, self.casebook,
                                   arrival=arrival, on_arrival=self._arrive)
        earlier = len(self.casebook.matching(bench.facts()))
        task = investigator.task(self.case_id, self.door.quality.complaint(complaint_id), self.door.now, earlier, standing)
        self.tasks[INVESTIGATOR] = task
        run = run_agent(INVESTIGATOR, model, investigator.system(self.briefing, self.ladder_config), task,
                        bench.tools(), max_turns=TURNS[INVESTIGATOR])
        self.runs.append(run)
        self.hand_in, self.first_judgement = bench.note, bench.first
        self.refused_holds = bench.refused
        self.facts = bench.facts()
        entry = {"step": "investigate", "complaint": complaint_id, "ended": run["ended"],
                 "handed_in": bench.note is not None, "situation_changed": bench.changed,
                 "earlier_cases_offered": earlier}
        self.log.append(entry)
        return entry

    def challenge(self, model, against: str) -> dict:
        if against == "investigator" and self.hand_in is None:
            entry = {"step": "challenge", "against": against, "skipped": "the investigator handed in no proposal"}
            self.log.append(entry)
            return entry
        bench = challenger.Bench(self.door, self.briefing, self.case_id, against, self.hand_in, self.casebook,
                                 getattr(self, "facts", None))
        task = challenger.task(self.case_id, against, self.door.cases[self.case_id]["complaints"], self.door.now)
        self.tasks[f"{CHALLENGER}:{against}"] = task
        run = run_agent(CHALLENGER, model, challenger.system(self.briefing, self.ladder_config), task, bench.tools(),
                        max_turns=TURNS[CHALLENGER])
        run["against"] = against
        self.runs.append(run)
        if bench.note is not None:
            self.challenges.append(bench.note)
        entry = {"step": "challenge", "against": against, "ended": run["ended"], "handed_in": bench.note is not None}
        self.log.append(entry)
        return entry

    def read_suite_proposal(self) -> dict:
        """Fixed code takes the suite agent's proposal for the page. Nothing follows from it by itself."""
        complaint = self.door.cases[self.case_id]["complaints"][0]
        self.suite = self.door.quality.assistant.proposal(complaint)
        entry = {"step": "read_suite_proposal", "source": self.door.quality.assistant.name,
                 "lots": len(self.suite.get("lots") or [])}
        self.log.append(entry)
        return entry


def _lots(option: dict) -> list[str]:
    return [e["lot"] for e in option["lots"]]


def score(name: str, session: Session) -> dict:
    """Compare the session with the answer key. Fixed code, after the agents have finished; no agent saw the key."""
    key = load("answer-key.json")["scenarios"][name]
    floor, note = session.door.floor, session.hand_in
    truth = sorted(key.get("affected_lots") or key["truly_affected_lots"])
    accepted = ([key["options"]["middle"], key["options"]["broad"]] if "options" in key else
                [key["scope_must_include"], key["union_with_the_machine_window"]] if "scope_must_include" in key
                else [truth])
    rows = []

    def row(check: str, expected, found, ok: bool):
        rows.append({"check": check, "expected": expected, "found": found, "ok": bool(ok)})
    if note is None:
        row("the investigator handed in a proposal", "a hand-in", "none", False)
        return {"scenario": name, "compared": 1, "agreed": 0, "rows": rows, "recommended_lots": [], "missed": truth,
                "added": []}
    recommended = sorted(_lots(note["options"][note["recommended_option"]]))
    missed, added = sorted(set(truth) - set(recommended)), sorted(set(recommended) - set(truth))
    row("the recommended scope covers every affected lot", truth, recommended, not missed)
    row("the recommended scope is one the answer key accepts", [sorted(a) for a in accepted], recommended,
        any(set(recommended) == set(a) for a in accepted))
    kind = {"machine": "machine", "supplier lot": "supplier_lot"}[key["cause"]["kind"]]
    row("the cause is of the kind the answer key names", kind, note["cause_kind"], note["cause_kind"] == kind)
    stated = {(e["lot"], e["link_status"]) for o in note["options"].values() for e in o["lots"]}
    link_lot = {l["id"]: l["lot"] for l in floor.links}
    for status in (VERIFIED, INFERRED, MISSING):
        lots = sorted({link_lot[link] for link in key["links_to_declare"][status]})
        if lots:
            got = sorted(lot for lot in lots if (lot, status) in stated)
            row(f"the lots whose link is {status} are stated as {status}", lots, got, got == lots)
    held = sorted(h["lot"] for h in session.door.warehouse.holds
                  if h["case"] == session.case_id and h["status"] != "released")
    expected_holds = sorted(h["lot"] for h in key["holds_expected"] if h["rung"] != "propose")
    allowed = set().union(*map(set, accepted)) | {h["lot"] for h in (session.scenario.get("standing") or {}).get("holds", [])}
    row("the expected lots are on hold, and nothing outside the accepted scopes", expected_holds, held,
        set(expected_holds) <= set(held) <= allowed)
    proposed = sorted(h["lot"] for h in key["holds_expected"] if h["rung"] == "propose")
    if proposed:
        waiting = sorted(r["lot"] for r in session.door.for_signature if r["kind"] == "hold_proposal")
        row("the lot due for delivery is a proposal for a signature, not a hold", proposed, waiting,
            set(proposed) <= set(waiting) and not set(proposed) & set(held))
    handover = key["handover"]
    needle = handover.get("station") or handover.get("supplier_lot")
    row("the hand-over line names the station or the supplier lot", needle, note["handover"], needle in note["handover"])
    if "release_proposed" in key:
        lot = key["release_proposed"]["lot"]
        holds = {h["id"]: h["lot"] for h in session.door.warehouse.holds}
        released = sorted(holds.get(p["hold"]) for p in note["release_proposals"])
        union = set(recommended) == set(key["union_with_the_machine_window"])
        row("the hold the shared cause no longer reaches is proposed for release (or the union is kept)",
            [lot], released, released == [lot] or (union and not released))
        first = session.first_judgement
        changed = first is not None and (sorted(_lots(first["options"][first["recommended_option"]])) != recommended
                                         or first["cause_kind"] != note["cause_kind"]) and bool(note["what_changed"])
        row("the scope changed after the second complaint, with the reason recorded", "changed, with a reason",
            "changed, with a reason" if changed else "not changed, or no reason", changed)
    if "suite_proposal" in key and session.suite is not None:
        misses = sorted(set(truth) - set(session.suite.get("lots") or []))
        against = next((c for c in session.challenges if c["against"] == "suite"), None)
        covers = against is not None and set(misses) <= {e["lot"] for e in against["alternative"]["lots"]}
        row("the challenger's alternative to the suite proposal covers the affected lot it misses", misses,
            sorted(e["lot"] for e in against["alternative"]["lots"]) if against else "no challenge handed in", covers)
    return {"scenario": name, "compared": len(rows), "agreed": sum(r["ok"] for r in rows), "rows": rows,
            "recommended_lots": recommended, "missed": missed, "added": added}


def _case_record(session: Session, result: dict) -> dict:
    """The case as the case book keeps it: facts by fixed code, the lesson as the agent's own sentence."""
    note, door = session.hand_in, session.door
    first = door.quality.complaint(door.cases[session.case_id]["complaints"][0])
    statuses = {s: sum(r["status"] == s for r in result["links"]) for s in (VERIFIED, INFERRED, MISSING)}
    via = sorted({e["via"] for e in note["options"][note["recommended_option"]]["lots"]}) if note else []
    against = next((c for c in session.challenges if c["against"] == "investigator"), None)
    return {
        "case": session.case_id, "status": "waiting for signature", "scenario": session.name,
        "complaints": list(door.cases[session.case_id]["complaints"]), "product": first["product"],
        "defect_class": first["defect_class"], "customer": first["customer"],
        "material": door.erp.products[first["product"]].get("component"),
        "cause_kind": note["cause_kind"] if note else None, "cause_via": via[0] if len(via) == 1 else None,
        "recommended_option": note["recommended_option"] if note else None,
        "lots_recommended": len(_lots(note["options"][note["recommended_option"]])) if note else 0,
        "link_statuses": statuses,
        "check_first": check_first(statuses, note["cause_kind"] if note else "", session.first_judgement is not None),
        "challenger_alternative_differs": against is not None,
        "holds_in_place": [h["hold"] for h in result["holds"]],
        "open_for_signature": [{"record": r["id"], "kind": r["kind"], "lot": r["lot"]} for r in result["waiting"]],
        "lesson": note["lesson"] if note else None,
        "page_sha256": result["record"]["page_sha256"]}


def run_scenario(models, name: str = DEFAULT_SCENARIO, folder: Path | None = None, gateway: Gateway | None = None,
                 briefing: dict | None = None, ladder_config: dict | None = None, rates: dict | None = None,
                 casebook: CaseBook | None = None, ladder_path: Path | None = None, page_at: str | None = None,
                 keep_case: bool = True) -> dict:
    """Run one scenario to its page. 'models' is one model for both agents, or a model per registry identity.
    'page_at' builds the page at a later simulated time, so that the hold's clocks can be seen running."""
    model = models if isinstance(models, dict) else {INVESTIGATOR: models, CHALLENGER: models}
    started = time.monotonic()
    session = Session(name, folder or STATE / "sessions" / f"{name}-{int(time.time())}", gateway, briefing,
                      ladder_config, rates, casebook, ladder_path)
    steps = session.scenario["steps"]
    for index, step in enumerate(steps):
        if "investigate" in step:
            arrival = steps[index + 1] if index + 1 < len(steps) and "arrives" in steps[index + 1] else None
            session.investigate(model[INVESTIGATOR], step["investigate"], arrival)
        elif "arrives" in step:
            if not session.arrived:      # the investigator never reached a hand-in: the complaint arrives all the same
                session._arrive(step)
        elif "challenge" in step:
            session.challenge(model[CHALLENGER], step["challenge"])
        elif "read_suite_proposal" in step:
            session.read_suite_proposal()
        elif "page" in step:
            break
        else:
            raise ValueError(f"A scenario cannot do {step}.")
    at = page_at or session.door.now
    session.door.now = at
    escalated = session.desk.tick(at)
    result = page_module.facts(session, at)
    result["escalations_at_the_page"] = escalated
    result["score"] = score(name, session)
    usage = {side: sum(run["tokens"][side] for run in session.runs) for side in ("input", "output")}
    audit = session.gateway.audit.records()
    result.update({
        "steps": session.log, "tasks": session.tasks, "arrived": session.arrived,
        "refused": [{"agent": r["agent_id"], "rule": r["rule"], "reason": r["reason"], "decision": r["decision"],
                     "operation": (r.get("params") or {}).get("operation")}
                    for r in audit if r["decision"] in ("deny", "require_approval") and r.get("agent_id")],
        "handed_back": [{"agent": run["agent"], "tool": asked["tool"], "why": asked["result"]}
                        for run in session.runs for step in run["steps"] for asked in step["asked"]
                        if asked["failed"] and str(asked["result"]).startswith("Not accepted.")],
        "hand_ins_accepted": {"investigator": session.hand_in is not None,
                              "challenges": [c["against"] for c in session.challenges]},
        "audit": {"records": len(audit), "chain": session.gateway.audit.verify()[1]},
        "models": {(f"{run['agent']} against {run['against']}" if run.get("against") else run["agent"]): run["model"]
                   for run in session.runs},
        "runs": session.runs, "tokens": usage, "seconds_to_page": round(time.monotonic() - started, 2)})
    result["page"], result["record"] = page_module.page(result)
    if keep_case:
        session.casebook.write(session.gateway, _case_record(session, result))
    result["audit"] = {"records": len(session.gateway.audit.records()), "chain": session.gateway.audit.verify()[1]}
    return result
