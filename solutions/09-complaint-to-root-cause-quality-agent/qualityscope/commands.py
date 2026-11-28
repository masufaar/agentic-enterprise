"""The person's commands: confirming and releasing a hold.

These are not agent tools. The connector does not offer them and no agent card
lists a tool for them. They are run by the Head of Quality Assurance, and each is
recorded with a reason. They are plain functions over the warehouse. The hold desk
(holds.py) calls them and adds what follows from a person's answer: the checked
case on the autonomy ladder, the proposals a person signs, and the clocks.

Stated plainly: the blueprint does not authenticate the person. The role is a
text handed in by the code that calls the command. In a company the command sits
behind the warehouse system's own sign-in.
"""
from . import DECIDER


class NotAccepted(ValueError):
    """The command was not accepted, with the reason."""


def _person(by: str, reason: str) -> None:
    if by != DECIDER:
        raise NotAccepted(f"Only the {DECIDER} confirms or releases a hold; '{by}' is not that role.")
    if not (reason or "").strip():
        raise NotAccepted("A reason is recorded with every confirmation and every release.")


def confirm_hold(warehouse, hold_id: str, by: str, reason: str, at: str, audit=None) -> dict:
    """The Head of Quality Assurance confirms a hold: the lot stays blocked."""
    _person(by, reason)
    hold = warehouse.confirm(hold_id, by, reason.strip(), at)
    _record(audit, "confirm", hold, by, reason)
    return hold


def release_hold(warehouse, hold_id: str, by: str, reason: str, at: str, audit=None) -> dict:
    """The Head of Quality Assurance releases a hold: the only way a lot is freed."""
    _person(by, reason)
    hold = warehouse.release(hold_id, by, reason.strip(), at)
    _record(audit, "release", hold, by, reason)
    return hold


def _record(audit, what: str, hold: dict, by: str, reason: str) -> None:
    if audit is not None:
        audit.append({"source": "person", "mode": "execute", "agent_id": None, "tool": f"wms.hold.{what}",
                      "params": {"hold": hold["id"], "lot": hold["lot"], "case": hold["case"]},
                      "decision": "allow", "rule": None, "reason": reason, "approved_by": by})
