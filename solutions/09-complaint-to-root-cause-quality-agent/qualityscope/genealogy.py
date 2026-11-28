"""The genealogy walk: from one lot to everything it shares a link with.

Fixed code, a tool, not an agent. A deterministic walk over the shop-floor system's
bookings:

  upstream   the stations the lot ran at (with shift and time) and the supplier lot
             booked into it (with its bin)
  forward    every sibling lot: the lots that ran at the same station within a stated
             number of days, and the lots that share a supplier lot

Every link comes back with its status, exactly as the shop-floor system holds it:

  verified   a recorded booking
  inferred   no booking; derived from time and place (a shared bin)
  missing    the bill of materials expects a booking and none is recorded

A sibling is reached over two links (this lot to the station or supplier lot, and
from there to the sibling). The path is as strong as its weaker link. A lot whose
booking is missing, and which was built while a supplier lot was on the floor of its
plant, is returned as 'missing': it can be neither tied to that supplier lot nor
cleared of it.

The walk judges nothing. Sharing a station or a supplier lot is not proof that a
sibling is affected; which siblings matter is for the investigator and the process data.
"""
from datetime import timedelta

from . import INFERRED, MISSING, STRENGTH, VERIFIED
from .systems import Shopfloor, SystemProblem, moment


def weakest(*statuses: str) -> str:
    return min(statuses, key=lambda s: STRENGTH[s])


def strongest(*statuses: str) -> str:
    return max(statuses, key=lambda s: STRENGTH[s])


def _assembly_start(floor: Shopfloor, lot_id: str):
    for link in floor.links_of[lot_id]:
        if link["kind"] == "station" and floor.stations[link["to"]]["kind"] == "assembly":
            return moment(link["start"])
    return None


def walk(floor: Shopfloor, lot_id: str, days: int = 5) -> dict:
    lot = floor.lot(lot_id)
    if type(days) is not int or days < 0:
        raise SystemProblem("'days' is a whole number of days, zero or more.")
    own = floor.links_of.get(lot_id, [])
    stations, supplier_lots, siblings = [], [], []

    for link in own:
        if link["kind"] != "station":
            continue
        stations.append({"link": link["id"], "station": link["to"], "kind": floor.stations[link["to"]]["kind"],
                         "start": link["start"], "end": link["end"], "shift": link["shift"],
                         "status": link["status"], "basis": link["basis"]})
        start = moment(link["start"])
        for other in floor.runs[link["to"]]:
            apart = (moment(other["start"]).date() - start.date()).days
            if other["lot"] == lot_id or abs(apart) > days:
                continue
            siblings.append({"lot": other["lot"], "via": {"kind": "station", "id": link["to"]},
                             "status": weakest(link["status"], other["status"]), "links": [link["id"], other["id"]],
                             "start": other["start"], "shift": other["shift"],
                             "relation": f"ran at {link['to']} {abs(apart)} day(s) "
                                         f"{'before' if apart < 0 else 'after'} this lot" if apart
                                         else f"ran at {link['to']} on the same day"})

    for link in own:
        if link["kind"] != "supplier_lot":
            continue
        if link["to"] is None:
            supplier_lots.append({"link": link["id"], "supplier_lot": None, "material": link["material"],
                                  "status": MISSING, "basis": link["basis"]})
            continue
        source = floor.supplier_lots[link["to"]]
        supplier_lots.append({"link": link["id"], "supplier_lot": source["id"], "material": source["material"],
                              "supplier": source["supplier"], "bin": link["bin"], "status": link["status"],
                              "basis": link["basis"], "delivered_to": sorted({st["plant"] for st in source["stays"]})})
        for other in floor.consumers.get(source["id"], []):
            if other["lot"] == lot_id:
                continue
            siblings.append({"lot": other["lot"], "via": {"kind": "supplier_lot", "id": source["id"]},
                             "status": weakest(link["status"], other["status"]), "links": [link["id"], other["id"]],
                             "plant": floor.lots[other["lot"]]["plant"], "bin": other["bin"],
                             "relation": f"{other['basis']} ({other['status']})"})
        for stay in source["stays"]:      # lots with no booking, built while this supplier lot was on that floor
            for other_id, other_lot in floor.lots.items():
                if other_id == lot_id or other_lot["plant"] != stay["plant"]:
                    continue
                gap = next((l for l in floor.links_of[other_id] if l["kind"] == "supplier_lot" and l["to"] is None
                            and l["material"] == source["material"]), None)
                built = _assembly_start(floor, other_id)
                if gap is None or built is None or not moment(stay["from"]) <= built <= moment(stay["to"]):
                    continue
                siblings.append({"lot": other_id, "via": {"kind": "supplier_lot", "id": source["id"]},
                                 "status": MISSING, "links": [link["id"], gap["id"]], "plant": stay["plant"], "bin": None,
                                 "relation": f"no booking recorded; built while {source['id']} was on the floor of "
                                             f"{stay['plant']}: it can be neither tied to it nor cleared of it"})

    siblings.sort(key=lambda s: (s["via"]["kind"], s["via"]["id"], s["lot"]))
    counts = {status: sum(1 for s in siblings if s["status"] == status) for status in (VERIFIED, INFERRED, MISSING)}
    return {"lot": lot_id, "plant": lot["plant"], "product": lot["product"], "qty": lot["qty"],
            "window_days": days,
            "upstream": {"stations": stations, "supplier_lots": supplier_lots},
            "siblings": siblings, "sibling_links_by_status": counts,
            "note": "Each status is the shop-floor system's own. A sibling shares a station or a supplier lot with "
                    "this lot; that is a link, not a finding. Station siblings are limited to the stated number of "
                    "days before and after this lot's run."}


def statuses(result: dict) -> dict[tuple[str, str], str]:
    """(lot, what it was reached through) -> status, for one walk result. The key a hand-in is checked against."""
    found = {(s["lot"], s["via"]["id"]): s["status"] for s in result["siblings"]}
    for own in result["upstream"]["stations"]:
        found[(result["lot"], own["station"])] = own["status"]
    for own in result["upstream"]["supplier_lots"]:
        if own["supplier_lot"] is not None:
            found[(result["lot"], own["supplier_lot"])] = own["status"]
    return found
