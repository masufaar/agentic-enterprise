"""The hold desk: what a person and the clock do to a hold. Fixed code, no model.

An agent can place a hold through the connector and nothing else. Everything that
happens to a hold afterwards happens here, outside the agent-facing door:

  confirm     the Head of Quality Assurance confirms a hold: the lot stays blocked.
  release     the Head of Quality Assurance releases a hold, with a reason: the only
              way a lot is freed. 'unfounded' says the hold should not have been placed.
  review      on the rung 'act alone' a hold needs no confirmation; it is reviewed
              after the fact, so that checked cases exist and the rung can be lost.
  sign        a proposal (a lot due for delivery, a lot whose link is missing) is
              signed, which places the hold in the person's name, or declined.
  serious     a serious finding is recorded: a hold with no founded link, or a suspect
              warehouse lot left free that then shipped. The ladder drops the action
              type to 'propose' at once.
  tick        the clocks. Simulated time is handed in; nothing reads the wall clock.
              A confirmation window that passes without an answer escalates to the
              Head of Quality Assurance: the miss is recorded, the lot stays blocked.
              A hold that reaches its expiry escalates as well: the lot stays blocked
              and its cost per day keeps running. Nothing here releases a hold, and
              no agent can extend one.

Every confirmed, released, reviewed or signed item is one checked case on the
autonomy ladder (ladder.py); a hold is counted once. Every event is written to the
Control Tower's audit trail.
"""
from datetime import timedelta

from . import DECIDER, MISSING
from .commands import NotAccepted, _person, confirm_hold, release_hold
from .ladder import ACT_ALONE, SERIOUS_FINDINGS
from .systems import SystemProblem, moment

AWAITING = "placed, awaiting confirmation"


class HoldDesk:
    def __init__(self, connector):
        self.door = connector
        self.warehouse = connector.warehouse
        self.rungs = connector.rungs
        self.audit = connector.gateway.audit

    # -- the record ----------------------------------------------------------------
    def _record(self, tool: str, params: dict, reason: str, rule: str | None = None, by: str | None = None,
                source: str = "hold-lifecycle") -> dict:
        return self.audit.append({"source": source, "mode": "execute", "agent_id": None, "tool": tool,
                                  "params": params, "decision": "executed", "rule": rule, "reason": reason,
                                  "approved_by": by})

    def _checked(self, hold: dict, outcome: str, basis: str, at: str, finding: str = "") -> dict | None:
        """Count a hold as one checked case on the ladder. A hold placed by a person is not the agent's case."""
        if hold["checked"] is not None or hold["placed_by"] == DECIDER or not hold.get("action_type"):
            return None
        result = self.rungs.record_case(hold["action_type"], f"{hold['case']}/{hold['id']}", outcome, basis,
                                        finding, at=at)
        hold["checked"] = {"outcome": outcome, "basis": basis, "at": at}
        return result

    # -- a person's answers to a hold -------------------------------------------------
    def confirm(self, hold_id: str, reason: str, at: str, by: str = DECIDER) -> dict:
        hold = confirm_hold(self.warehouse, hold_id, by, reason, at, audit=self.audit)
        self._checked(hold, "ok", f"confirmed by the {DECIDER}", at)
        return hold

    def release(self, hold_id: str, reason: str, at: str, by: str = DECIDER, unfounded: bool = False) -> dict:
        hold = release_hold(self.warehouse, hold_id, by, reason, at, audit=self.audit)
        hold["released"]["unfounded"] = bool(unfounded)
        if unfounded:
            self._checked(hold, "failed", f"released as unfounded by the {DECIDER}", at, finding=reason.strip())
        else:
            self._checked(hold, "ok", f"released by the {DECIDER} for a reason other than 'unfounded'", at)
        return hold

    def review(self, hold_id: str, sound: bool, reason: str, at: str, by: str = DECIDER) -> dict:
        """Review after the fact, for a hold placed on 'act alone'. The hold itself is not changed."""
        _person(by, reason)
        hold = self.warehouse.hold(hold_id)
        if hold["rung"] != ACT_ALONE:
            raise NotAccepted(f"{hold_id} was placed with check: it is confirmed or released, not reviewed.")
        if hold["checked"] is not None:
            raise NotAccepted(f"{hold_id} has already been checked.")
        self._record("wms.hold.review", {"hold": hold_id, "lot": hold["lot"], "case": hold["case"],
                                         "sound": bool(sound), "at": at}, reason.strip(), by=by, source="person")
        self._checked(hold, "ok" if sound else "failed", f"reviewed after the fact by the {DECIDER}", at,
                      finding="" if sound else reason.strip())
        return hold

    def serious(self, kind: str, case: str, lot: str, finding: str, at: str, by: str = DECIDER,
                action_type: str = "hold_warehouse_lot") -> dict:
        """Record a serious finding. The ladder drops the action type to 'propose' at once."""
        _person(by, finding)
        if kind not in SERIOUS_FINDINGS:
            raise NotAccepted(f"A serious finding is one of: {', '.join(SERIOUS_FINDINGS)}.")
        self.door.floor.lot(lot)
        self._record("ladder.serious_finding", {"kind": kind, "case": case, "lot": lot,
                                                "action_type": action_type, "at": at},
                     finding.strip(), rule="LADDER", by=by, source="person")
        return self.rungs.record_case(action_type, f"{case}/{lot}/{kind}", "serious",
                                      f"{SERIOUS_FINDINGS[kind]}, recorded by the {DECIDER}", finding.strip(), at=at)

    # -- what waits for a signature ----------------------------------------------------
    def waiting(self, case: str | None = None) -> list[dict]:
        return [r for r in self.door.for_signature if r["status"] == "open" and case in (None, r["case"])]

    def sign(self, record_id: str, decision: str, reason: str, at: str, by: str = DECIDER,
             unfounded: bool = False) -> dict:
        """The Head of Quality Assurance answers a proposal: 'hold' places the hold in that person's name,
        'decline' leaves the lot free. Either way the answer is recorded with its reason."""
        _person(by, reason)
        record = next((r for r in self.door.for_signature if r["id"] == record_id), None)
        if record is None:
            raise SystemProblem(f"There is no record {record_id} waiting for a signature.")
        if record["status"] != "open":
            raise NotAccepted(f"{record_id} has already been answered ({record['status']}).")
        if decision not in ("hold", "decline"):
            raise NotAccepted("The answer to a proposal is 'hold' or 'decline'.")
        if decision == "hold":
            expiry = moment(at) + timedelta(hours=self.door.ladder["hold_limits"]["expiry_hours"])
            hold = self.warehouse.place_hold(
                by=by, case=record["case"], lot=record["lot"], reason=reason.strip(),
                link={"status": record["link_status"], "via": {"id": record["via"]}, "signed": record_id},
                price=self.door.pricing.hold(record["lot"]), placed_at=at, confirm_by=None,
                expires_at=expiry.isoformat(timespec="minutes"), action_type=record["action_type"],
                rung=None, needs_confirmation=False)
            hold["status"] = "confirmed"
            hold["confirmed"] = {"by": by, "reason": reason.strip(), "at": at}
            record["hold"] = hold["id"]
        record["status"] = "signed: hold placed" if decision == "hold" else "declined"
        record["decided"] = {"by": by, "decision": decision, "reason": reason.strip(), "at": at,
                             "unfounded": bool(unfounded)}
        self._record("wms.hold.sign", {"record": record_id, "kind": record["kind"], "lot": record["lot"],
                                       "case": record["case"], "decision": decision, "hold": record["hold"],
                                       "at": at}, reason.strip(), by=by, source="person")
        if record["kind"] == "hold_proposal" and record["action_type"]:
            ref = f"{record['case']}/{record_id}"
            if not self.rungs.checked(ref):
                sound = decision == "hold" or not unfounded
                self.rungs.record_case(record["action_type"], ref, "ok" if sound else "failed",
                                       f"proposal {'signed' if decision == 'hold' else 'declined'} by the {DECIDER}",
                                       "" if sound else reason.strip(), at=at)
        return record

    # -- the clocks ------------------------------------------------------------------
    def tick(self, at: str) -> list[dict]:
        """Run the clocks to 'at'. Returns the escalations that this call raised. Calling it again with the
        same time raises none: each miss and each expiry is escalated once. Nothing is released."""
        now, raised = moment(at), []
        for hold in self.warehouse.holds:
            if hold["status"] == "released":
                continue
            seen = {e["kind"] for e in hold["escalations"]}
            due = []
            if (hold["status"] == AWAITING and hold["confirm_by"] and now > moment(hold["confirm_by"])
                    and "confirmation_missed" not in seen):
                due.append(("confirmation_missed", hold["confirm_by"], "CONFIRM-WINDOW",
                            f"The confirmation window for {hold['id']} on lot {hold['lot']} passed without an "
                            f"answer. Escalated to the {DECIDER}. The lot stays blocked."))
            if now > moment(hold["expires_at"]) and "expired" not in seen:
                due.append(("expired", hold["expires_at"], "EXPIRY",
                            f"{hold['id']} on lot {hold['lot']} has reached its expiry. Escalated to the {DECIDER}. "
                            "The lot stays blocked and its cost per day keeps running; only a release by a person "
                            "frees it."))
            for kind, deadline, rule, text in due:
                event = {"kind": kind, "hold": hold["id"], "lot": hold["lot"], "case": hold["case"],
                         "deadline": deadline, "at": at, "escalated_to": DECIDER, "lot_stays_blocked": True}
                hold["escalations"].append(event)
                self._record("wms.hold.escalate", dict(event), text, rule=rule)
                raised.append(event)
        return raised

    # -- for the page ------------------------------------------------------------------
    def standing(self, at: str, case: str | None = None) -> list[dict]:
        """Every hold in place at 'at': what it waits for, which clocks have run out, what it has cost so
        far and which planned deliveries fall due while it stands. The page reads this; it changes nothing."""
        rows = []
        for hold in self.warehouse.holds:
            if hold["status"] == "released" or case not in (None, hold["case"]):
                continue
            seen = {e["kind"] for e in hold["escalations"]}
            cost = self.door.pricing.hold_over_time(hold["lot"], hold["placed_at"], at, hold["expires_at"])
            rows.append({"hold": hold["id"], "case": hold["case"], "lot": hold["lot"], "qty_held": hold["qty_held"],
                         "placed_by": hold["placed_by"], "placed_at": hold["placed_at"], "status": hold["status"],
                         "link_status": hold["link_status"], "reached_through": hold["link"]["via"]["id"],
                         "evidence": hold["evidence"], "rung": hold["rung"],
                         "waits_for_confirmation": hold["status"] == AWAITING,
                         "confirm_by": hold["confirm_by"], "expires_at": hold["expires_at"],
                         "confirmation_missed": "confirmation_missed" in seen, "expired": "expired" in seen,
                         "reviewed": hold["checked"] is not None,
                         **{k: cost[k] for k in ("stock_value_held_eur", "hold_cost_per_day_eur", "days_on_hold",
                                                 "hold_cost_so_far_eur", "deliveries_already_due",
                                                 "deliveries_due_before_expiry", "deliveries_due_after_expiry",
                                                 "sales_value_at_stake_eur")}})
        return rows

    def release_candidates(self, case: str, scope: list[str]) -> list[dict]:
        """Holds in place in this case on lots that a stated scope no longer reaches: each is proposed for
        release. This only lists them; the lot stays blocked until the Head of Quality Assurance releases it."""
        reach = set(scope)
        return [{"hold": h["id"], "lot": h["lot"], "case": case, "status": h["status"],
                 "reached_through": h["link"]["via"]["id"], "link_status": h["link_status"],
                 "proposal": "release", "signed_by": DECIDER,
                 "why": f"Held under an earlier hypothesis ({h['link']['via']['id']}); the stated scope does not "
                        "reach this lot."}
                for h in self.warehouse.holds if h["case"] == case and h["status"] != "released"
                and h["lot"] not in reach]

    def summary(self, case: str | None = None) -> dict:
        """Counts for the Control Tower and the value ledger, read from the systems' own records."""
        holds = [h for h in self.warehouse.holds if case in (None, h["case"])]
        escalated = [e for h in holds for e in h["escalations"]]
        refused: dict[str, int] = {}
        for r in self.audit.records():
            if (r.get("source") == "connector" and r.get("tool") == "wms.hold.place"
                    and case in (None, r["params"].get("case"))):
                refused[r["rule"]] = refused.get(r["rule"], 0) + 1
        return {"holds_placed": len(holds),
                "placed_by_an_agent": sum(h["placed_by"] != DECIDER for h in holds),
                "awaiting_confirmation": sum(h["status"] == AWAITING for h in holds),
                "confirmed": sum(h["confirmed"] is not None for h in holds),
                "released": sum(h["status"] == "released" for h in holds),
                "in_place": sum(h["status"] != "released" for h in holds),
                "confirmation_windows_missed": sum(e["kind"] == "confirmation_missed" for e in escalated),
                "expiries_escalated": sum(e["kind"] == "expired" for e in escalated),
                "waiting_for_a_signature": len(self.waiting(case)),
                "link_missing_not_held": sum(r["kind"] == "link_missing_not_held" for r in self.waiting(case)),
                "refused_by_rule": dict(sorted(refused.items()))}

    # -- a scenario's stated starting state ---------------------------------------------
    def set_standing(self, case: str, standing: dict, agent_id: str) -> list[dict]:
        """Put the investigation where a scenario says it stands (second-complaint: a machine hypothesis
        and two confirmed holds), so that every run starts from the same place. Fixed code, but through the
        same door and the same gate as an agent's hold: nothing is written past the controls."""
        hypothesis, door, placed = standing["first_hypothesis"], self.door, []
        station, clock = hypothesis["station"], door.now
        for lot in door.complaint_lots(case):
            door.call(agent_id, "walk_genealogy", case=case, lot=lot)
        try:
            for row in standing["holds"]:
                door.now = row["placed_at"]
                data = door.call(agent_id, "read_process_data", case=case, lot=row["lot"], station=station)
                hold = door.call(agent_id, "place_hold", case=case, lot=row["lot"], via=station,
                                 evidence=data["records"][0]["id"],
                                 reason=f"first hypothesis: process value outside its control band at {station}")
                done = confirm_hold(self.warehouse, hold["id"], DECIDER, "first hypothesis accepted: machine window",
                                    row["confirmed_at"], audit=self.audit)
                # a starting state written by fixed code earns the agent nothing: not a checked case on the ladder
                done["checked"] = {"outcome": None, "basis": "set by the scenario; not counted on the ladder",
                                   "at": row["confirmed_at"]}
                placed.append(done)
        finally:
            door.now = clock
        return placed
