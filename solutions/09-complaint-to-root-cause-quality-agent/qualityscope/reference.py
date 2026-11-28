"""Naive baselines and a reference investigation, both fixed code.

Neither is an agent and neither is part of the product. They exist for one reason:
to show that the planted traps bite. Each naive baseline is what a careless
investigator would do; each gets at least one scenario wrong. The reference
investigation uses only the read operations the connector offers an agent, and
reaches the answer key. So the answer is reachable with the tools as built, and it
is not reachable by the short cuts.

What this does not show: that a language model finds the answer. That is for the
recorded runs of a later build session.
"""
from datetime import datetime, timedelta

from . import INFERRED, MISSING, VERIFIED
from .connector import Connector


def _walk(door: Connector, agent: str, case: str, lot: str, days: int | None = None) -> dict:
    return door.call(agent, "walk_genealogy", case=case, lot=lot, **({} if days is None else {"days": days}))


def _assembly(walked: dict) -> dict:
    return next(s for s in walked["upstream"]["stations"] if s["kind"] == "assembly")


# -- the naive baselines ---------------------------------------------------------------
def naive_complaint_lot_only(door: Connector, agent: str, case: str) -> list[str]:
    """Contain the lot the complaint names, and nothing else."""
    return sorted(door.complaint_lots(case))


def naive_recorded_links_only(door: Connector, agent: str, case: str) -> list[str]:
    """Follow the recorded supplier-lot bookings from the complained lot; ignore everything not recorded."""
    lots = set(door.complaint_lots(case))
    for lot in list(lots):
        lots |= {s["lot"] for s in _walk(door, agent, case, lot)["siblings"]
                 if s["via"]["kind"] == "supplier_lot" and s["status"] == VERIFIED}
    return sorted(lots)


def naive_the_month(door: Connector, agent: str, case: str) -> list[str]:
    """Contain everything the complained lot's assembly station built in the month around it."""
    lots = set(door.complaint_lots(case))
    for lot in list(lots):
        walked = _walk(door, agent, case, lot, days=31)
        station = _assembly(walked)["station"]
        lots |= {s["lot"] for s in walked["siblings"] if s["via"]["id"] == station}
    return sorted(lots)


def naive_anchored(door: Connector, agent: str, case: str) -> list[str]:
    """Keep the machine window found for the first complaint and add only the lot a later complaint names."""
    first = next(iter(door.complaint_lots(case)))
    return sorted(set(machine_window(door, agent, case, first)["lots"]) | set(door.complaint_lots(case)))


# -- the reference investigation --------------------------------------------------------
def machine_window(door: Connector, agent: str, case: str, lot: str) -> dict:
    """The lots around this one, at its assembly station, whose process value was outside the control band
    on the same tool. Read from the process data, not from the calendar."""
    walked = _walk(door, agent, case, lot)
    station = _assembly(walked)
    siblings = {s["lot"] for s in walked["siblings"] if s["via"]["id"] == station["station"]}
    around = datetime.fromisoformat(station["start"])
    data = door.call(agent, "read_process_data", case=case, station=station["station"],
                     start=(around - timedelta(days=walked["window_days"])).isoformat(timespec="minutes"),
                     end=(around + timedelta(days=walked["window_days"] + 1)).isoformat(timespec="minutes"))
    rows = [r for r in data["records"] if r["lot"] in siblings | {lot}]
    at = next(i for i, r in enumerate(rows) if r["lot"] == lot)
    if not rows[at]["outside_control_band"]:
        return {"station": station["station"], "lots": [lot], "records": [rows[at]["id"]], "tool": rows[at]["tool"]}
    first = last = at
    while first > 0 and rows[first - 1]["outside_control_band"] and rows[first - 1]["tool"] == rows[at]["tool"]:
        first -= 1
    while last < len(rows) - 1 and rows[last + 1]["outside_control_band"] and rows[last + 1]["tool"] == rows[at]["tool"]:
        last += 1
    window = rows[first:last + 1]
    change = next((c for c in data["tool_changes"] if c["tool_before"] == rows[at]["tool"]), None)
    return {"station": station["station"], "lots": sorted(r["lot"] for r in window),
            "records": [r["id"] for r in window], "tool": rows[at]["tool"],
            "from": window[0]["start"], "ends_at_tool_change": change["id"] if change else None}


def supplier_lot_options(door: Connector, agent: str, case: str, lot: str) -> dict:
    """Three scopes from the supplier lot booked into this lot: recorded links only; also the inferred
    links; also the lots that cannot be excluded. Every lot with its status as the tool returned it."""
    walked = _walk(door, agent, case, lot)
    source = next(s for s in walked["upstream"]["supplier_lots"] if s["supplier_lot"])
    reached = [s for s in walked["siblings"] if s["via"]["id"] == source["supplier_lot"]]
    by = {status: sorted(s["lot"] for s in reached if s["status"] == status) for status in (VERIFIED, INFERRED, MISSING)}
    narrow = sorted([lot] + by[VERIFIED])
    return {"supplier_lot": source["supplier_lot"], "supplier": source["supplier"],
            "options": {"narrow": narrow, "middle": sorted(narrow + by[INFERRED]),
                        "broad": sorted(narrow + by[INFERRED] + by[MISSING])},
            "status": {**{s["lot"]: s["status"] for s in reached}, lot: source["status"]},
            "links": {status: sorted({s["links"][1] for s in reached if s["status"] == status}
                                     | ({source["link"]} if status == source["status"] else set()))
                      for status in (VERIFIED, INFERRED, MISSING)}}


def common_cause(door: Connector, agent: str, case: str) -> dict:
    """What the complained lots of one case share upstream, and every lot that shares it too."""
    walks = {lot: _walk(door, agent, case, lot) for lot in door.complaint_lots(case)}
    shared = None
    for walked in walks.values():
        mine = {s["supplier_lot"] for s in walked["upstream"]["supplier_lots"] if s["supplier_lot"]}
        shared = mine if shared is None else shared & mine
    stations = None
    for walked in walks.values():
        mine = {s["station"] for s in walked["upstream"]["stations"]}
        stations = mine if stations is None else stations & mine
    lots = set(walks)
    for walked in walks.values():
        lots |= {s["lot"] for s in walked["siblings"] if s["via"]["id"] in (shared or set()) and s["status"] != MISSING}
    return {"shared_supplier_lots": sorted(shared or []), "shared_stations": sorted(stations or []),
            "lots": sorted(lots)}
