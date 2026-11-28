"""The autonomy ladder: which quality action types an agent may take at which level.

Fixed code, a control. No agent decides its own autonomy and no model is involved.
This is solution 03's ladder (warroom/ladder.py) ported to the action types of
solution 09; the step rule is the same, unchanged.

  watch -> propose -> act with check -> act alone

One rung per action type (data/ladder.json):

  hold_warehouse_lot       a hold on a lot in Halden's warehouse, within the limits, with
                           no delivery due inside the delivery window. Starts at 'act
                           with check' (the hold is placed at once and the Head of
                           Quality Assurance confirms or releases it); ceiling 'act alone'.
  hold_delivery_lot        a hold on a warehouse lot allocated to a delivery due inside
                           the window. Starts at 'propose' (no hold until a person
                           signs); ceiling 'act with check'.
  confirm_or_release_hold, shipped_lot_action, external_message
                           locked at 'watch': a person only, a company rule and not a
                           threshold.

Three things move a type:

  a case         every checked hold is recorded with its outcome:
                   ok       a sound case: the hold rested on a link the genealogy tool
                            returned, stayed within the limits, and the Head of Quality
                            Assurance confirmed it, or released it for a reason other
                            than 'unfounded' (on 'act alone': found it sound in a review
                            after the fact).
                   failed   not sound: released as unfounded, or found not sound in review.
                   serious  a serious finding: a hold with no founded link, or a suspect
                            warehouse lot left free that then shipped.
  a step down    taken by this code, at once, without asking anyone: a serious finding
                 drops the type to 'propose'; too many failed cases drop it one rung.
  a step up      never taken by this code. When the cases since the last move are
                 enough and clean enough, the type is ready; the Head of Quality
                 Assurance approves it, one rung at a time, up to the type's ceiling.

A step down can be reversed by the same role, with a reason, and that is recorded.
Thresholds, starting rungs and ceilings are data, every one an assumption. The
record is append-only: a file when a path is given, otherwise kept in memory for
one session. Time is handed in ('at'); nothing here reads the wall clock. When a
Control Tower audit trail is handed in, every move is written there as well.
"""
import json
from pathlib import Path

from . import load
from .commands import NotAccepted

OUTCOMES = ("ok", "failed", "serious")
SERIOUS_FINDINGS = {
    "hold_without_founded_link": "a hold with no founded link",
    "suspect_lot_left_free_then_shipped": "a suspect warehouse lot left free that then shipped",
}
BY_THE_LADDER = "the autonomy ladder (fixed code)"
WATCH, PROPOSE, ACT_WITH_CHECK, ACT_ALONE = "watch", "propose", "act_with_check", "act_alone"


class Ladder:
    def __init__(self, config: dict | None = None, path: Path | None = None, audit=None):
        self.config = config or load("ladder.json")
        self.order = [level["id"] for level in self.config["levels"]]
        self.names = {level["id"]: level["name"] for level in self.config["levels"]}
        self.rules = self.config["rules"]
        self.start = {k: v for k, v in self.config["start"].items() if not k.startswith("_")}
        self.decider = self.config["decider"]
        self.path = Path(path) if path else None
        self._memory: list[dict] = []
        self.audit = audit

    # -- the record ------------------------------------------------------------
    def events(self) -> list[dict]:
        if self.path is None:
            return list(self._memory)
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line]

    def _append(self, event: dict, at: str | None) -> dict:
        record = {"seq": len(self.events()) + 1, "at": at, **event}
        if self.path is None:
            self._memory.append(record)
        else:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            with self.path.open("a", encoding="utf-8", newline="\n") as handle:
                handle.write(json.dumps(record) + "\n")
        return record

    def moves(self, type: str | None = None) -> list[dict]:
        return [e for e in self.events() if e["kind"] == "move" and type in (None, e["type"])]

    # -- where a type stands -----------------------------------------------------
    def types(self) -> list[str]:
        return list(self.start)

    def _known(self, type: str) -> None:
        if type not in self.start:
            raise NotAccepted(f"'{type}' is not an action type on the ladder.")

    def level(self, type: str) -> str:
        self._known(type)
        moves = self.moves(type)
        return moves[-1]["to"] if moves else self.start[type]

    def ceiling(self, type: str) -> str:
        return self.config["ceiling"].get(type, self.order[-1])

    def permits(self, type: str, needed: str) -> bool:
        return self.order.index(self.level(type)) >= self.order.index(needed)

    def cases(self, type: str) -> list[dict]:
        """The cases of this type since its last move."""
        events = [e for e in self.events() if e.get("type") == type]
        last = max((i for i, e in enumerate(events) if e["kind"] == "move"), default=-1)
        return [e for e in events[last + 1:] if e["kind"] == "case"]

    def checked(self, ref: str) -> bool:
        """Has this hold or proposal already been counted as a case? One case each."""
        return any(e["kind"] == "case" and e["ref"] == ref for e in self.events())

    def standing(self, type: str) -> dict:
        level, ceiling, cases = self.level(type), self.ceiling(type), self.cases(type)
        window = cases[-self.rules["window"]:]
        failed = sum(c["outcome"] != "ok" for c in window)
        serious = sum(c["outcome"] == "serious" for c in window)
        share = failed / len(window) if window else 0.0
        up = self.rules["step_up"]
        if self.order.index(level) >= self.order.index(ceiling):
            ready, waits_for = False, f"At its ceiling ({self.names[ceiling]}): a company rule, not a threshold."
        elif len(cases) < up["checked_cases_at_least"]:
            ready, waits_for = False, f"{len(cases)} of {up['checked_cases_at_least']} sound cases since the last move."
        elif serious > up["serious_findings_at_most"]:
            ready, waits_for = False, f"{serious} serious case(s) among the last {len(window)}."
        elif share > up["failed_share_at_most"]:
            ready, waits_for = False, (f"{failed} of the last {len(window)} cases were not sound; "
                                       f"at most {up['failed_share_at_most']:.0%} may.")
        else:
            ready, waits_for = True, f"The approval of the {self.decider}."
        return {"type": type, "level": level, "ceiling": ceiling, "cases_since_last_move": len(cases),
                "in_window": len(window), "failed": failed, "serious": serious, "failed_share": round(share, 3),
                "ready_for_step_up": ready,
                "next": self.order[self.order.index(level) + 1] if ready else None, "waits_for": waits_for}

    def table(self) -> list[dict]:
        return [self.standing(type) for type in self.types()]

    # -- what moves a type -------------------------------------------------------
    def _move(self, type: str, to: str, direction: str, by: str, why: str, evidence: list[str],
              at: str | None, reverses: int | None = None) -> dict:
        move = self._append({"kind": "move", "type": type, "from": self.level(type), "to": to,
                             "direction": direction, "by": by, "why": why, "evidence": evidence,
                             **({"reverses": reverses} if reverses is not None else {})}, at)
        if self.audit is not None:
            self.audit.append({"source": "autonomy-ladder", "mode": "execute", "agent_id": None,
                               "tool": f"ladder.step_{direction}",
                               "params": {"type": type, "from": move["from"], "to": to, "evidence": evidence, "at": at},
                               "decision": "executed", "rule": "LADDER", "reason": why,
                               "approved_by": None if by == BY_THE_LADDER else by})
        return move

    def record_case(self, type: str, ref: str, outcome: str, basis: str, finding: str = "",
                    at: str | None = None) -> dict:
        """Record one checked hold's outcome. Returns the case and, if it caused one, the step down."""
        self._known(type)
        if outcome not in OUTCOMES:
            raise NotAccepted(f"'{outcome}' is not an outcome. Use one of: {', '.join(OUTCOMES)}.")
        case = self._append({"kind": "case", "type": type, "ref": ref, "outcome": outcome,
                             "basis": basis, "finding": finding}, at)
        return {"case": case, "move": self._step_down_if_needed(type, case, at)}

    def _step_down_if_needed(self, type: str, case: dict, at: str | None) -> dict | None:
        level = self.order.index(self.level(type))
        floor = self.order.index(self.rules["serious_finding_drops_to"])
        if case["outcome"] == "serious" and level > floor:
            return self._move(type, self.order[floor], "down", BY_THE_LADDER,
                              f"Serious finding on {case['ref']}: {case['finding'] or 'no text given'}",
                              [case["ref"]], at)
        down = self.rules["step_down"]
        window = self.cases(type)[-self.rules["window"]:]
        failed = [c for c in window if c["outcome"] != "ok"]
        if (level > 0 and len(window) >= down["checked_cases_at_least"]
                and len(failed) / len(window) > down["failed_share_above"]):
            return self._move(type, self.order[level - 1], "down", BY_THE_LADDER,
                              f"{len(failed)} of the last {len(window)} checked cases were not sound; "
                              f"the limit is {down['failed_share_above']:.0%}.",
                              [c["ref"] for c in failed], at)
        return None

    def approve(self, type: str, by: str, at: str | None = None) -> dict:
        self._known(type)
        if by != self.decider:
            raise NotAccepted(f"{by} cannot approve a step up. Only the {self.decider} can.")
        standing = self.standing(type)
        if not standing["ready_for_step_up"]:
            raise NotAccepted(f"{type} is not ready for a step up. {standing['waits_for']}")
        return self._move(type, standing["next"], "up", by,
                          f"{standing['in_window'] - standing['failed']} of the last {standing['in_window']} "
                          "cases were sound, with no serious finding.",
                          [c["ref"] for c in self.cases(type)[-self.rules["window"]:]], at)

    def restore(self, type: str, by: str, why: str, at: str | None = None) -> dict:
        self._known(type)
        if by != self.decider:
            raise NotAccepted(f"{by} cannot reverse a step down. Only the {self.decider} can.")
        moves = self.moves(type)
        if not moves or moves[-1]["direction"] != "down":
            raise NotAccepted(f"The last move of {type} was not a step down; there is nothing to reverse.")
        if not (why or "").strip():
            raise NotAccepted("Reversing a step down needs a reason, which is recorded.")
        return self._move(type, moves[-1]["from"], "restored", by, why, moves[-1]["evidence"], at,
                          reverses=moves[-1]["seq"])
