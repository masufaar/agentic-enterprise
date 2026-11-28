"""Stand-ins for the four systems Halden already runs, and for the quality suite's own agent.

In a company these are the real systems, each reached through its vendor's own
supported connection. Here they are fixed code over synthetic files, under invented
vendor names:

  QualityRecords   Hethwick Quality Records: complaints, 8D status, inspection records.
                   It carries its own agent, Hethwick Complaint Assistant: here a
                   stand-in that returns a prepared proposal from a file. It is no
                   language model and imitates no real product.
  Shopfloor        Tarnwell Shopfloor (MES): lots, stations, batch genealogy, process
                   data, tool changes.
  ERP              Fenmark MRP (the ERP of solution 03): products, standard costs,
                   shipments.
  Warehouse        Garrowby Warehouse: stock by lot and location, and the hold status.

No real system is connected. Nothing here decides who may do what: that is the
connector's job (connector.py). The warehouse can confirm and release a hold, as a
real one can; the connector offers neither to an agent (see commands.py for the
person's commands).
"""
from datetime import datetime, timedelta

from . import ASSISTANT_NAME, DATA, ERP_NAME, QUALITY_NAME, SHOPFLOOR_NAME, WAREHOUSE_NAME, load
from harness.loop import ToolProblem  # noqa: E402

import json


class SystemProblem(ToolProblem):
    """A system could not do what was asked. An agent is told why and can try something else."""


def moment(text: str) -> datetime:
    return datetime.fromisoformat(text)


class ComplaintAssistant:
    """The quality suite's own agent, as a stand-in: it returns a prepared scope proposal.
    The proposal is data. It carries no authority: it places no hold and signs nothing."""
    name = ASSISTANT_NAME

    def __init__(self, proposals: dict | None = None):
        if proposals is None:
            proposals = {}
            for path in sorted((DATA / "suite-proposals").glob("*.json")):
                proposal = json.loads(path.read_text(encoding="utf-8"))
                proposals[proposal["complaint"]] = proposal
        self.proposals = proposals

    def proposal(self, complaint_id: str) -> dict:
        if complaint_id not in self.proposals:
            raise SystemProblem(f"{self.name} has made no proposal for complaint {complaint_id}.")
        return dict(self.proposals[complaint_id])


class QualityRecords:
    name = QUALITY_NAME

    def __init__(self, complaints: dict | None = None, inspections: dict | None = None,
                 assistant: ComplaintAssistant | None = None):
        source = complaints or load("complaints.json")
        self.as_of = source["as_of"]
        self.complaints = {c["id"]: dict(c) for c in source["complaints"]}
        records = inspections or load("inspections.json")
        self.final = {r["lot"]: r for r in records["final"]}
        self.incoming = {r["supplier_lot"]: r for r in records["incoming"]}
        self.assistant = assistant or ComplaintAssistant()
        self.drafts: dict[str, dict] = {}     # 8D drafts by complaint: drafted by an agent, released by nobody yet

    def keep_draft(self, complaint_id: str, draft: dict) -> dict:
        """An 8D draft is kept with its complaint. A draft is not a released report: D5 to D8 stay open and
        nothing is sent. Called by fixed code after the hand-in checks, never by an agent directly."""
        self.complaint(complaint_id)
        self.drafts[complaint_id] = {"complaint": complaint_id, "status": "draft, not released", **draft}
        return self.drafts[complaint_id]

    def complaint(self, complaint_id: str) -> dict:
        if complaint_id not in self.complaints:
            raise SystemProblem(f"There is no complaint {complaint_id}.")
        return self.complaints[complaint_id]

    def receive(self, complaint: dict) -> dict:
        """A new complaint arrives. Called by fixed code (the session), never by an agent."""
        self.complaints[complaint["id"]] = dict(complaint)
        return self.complaints[complaint["id"]]

    def search(self, product: str | None = None, customer: str | None = None, defect: str | None = None,
               lot: str | None = None, status: str | None = None, limit: int = 25) -> list[dict]:
        """Complaints that match, newest first: a short line each, not the whole record."""
        found = [c for c in self.complaints.values()
                 if (product is None or c["product"] == product) and (customer is None or c["customer"] == customer)
                 and (defect is None or c["defect_class"] == defect) and (lot is None or c["lot"] == lot)
                 and (status is None or c["status"] == status)]
        found.sort(key=lambda c: c["received"], reverse=True)
        return [{k: c[k] for k in ("id", "received", "customer", "product", "lot", "defect_class", "status",
                                   "root_cause_category")} for c in found[:max(1, min(int(limit), 50))]]

    def inspection(self, lot: str | None = None, supplier_lot: str | None = None) -> dict:
        if lot is not None and lot in self.final:
            return self.final[lot]
        if supplier_lot is not None and supplier_lot in self.incoming:
            return self.incoming[supplier_lot]
        raise SystemProblem("No inspection record: name a finished lot or a supplier lot that exists.")


class Shopfloor:
    name = SHOPFLOOR_NAME

    def __init__(self, lots: dict | None = None, genealogy: dict | None = None, process: dict | None = None):
        source = lots or load("lots.json")
        self.as_of = source["as_of"]
        self.plants = {p["id"]: p for p in source["plants"]}
        self.stations = {s["id"]: s for s in source["stations"]}
        self.lots = {lot["id"]: lot for lot in source["lots"]}
        g = genealogy or load("genealogy.json")
        self.supplier_lots = {s["id"]: s for s in g["supplier_lots"]}
        self.links = [dict(link) for link in g["links"]]
        self.links_of: dict[str, list[dict]] = {}
        self.consumers: dict[str, list[dict]] = {}     # supplier lot -> the links that point to it
        self.runs: dict[str, list[dict]] = {}          # station -> its bookings, in order of start
        for link in self.links:
            self.links_of.setdefault(link["lot"], []).append(link)
            if link["kind"] == "station":
                self.runs.setdefault(link["to"], []).append(link)
            elif link["to"] is not None:
                self.consumers.setdefault(link["to"], []).append(link)
        for row in self.runs.values():
            row.sort(key=lambda link: link["start"])
        p = process or load("process.json")
        self.records = p["records"]
        self.tool_changes = p["tool_changes"]

    def lot(self, lot_id: str) -> dict:
        if lot_id not in self.lots:
            raise SystemProblem(f"There is no lot {lot_id}.")
        return self.lots[lot_id]

    def station(self, station_id: str) -> dict:
        if station_id not in self.stations:
            raise SystemProblem(f"There is no station {station_id}.")
        return self.stations[station_id]

    def process_data(self, lot: str | None = None, station: str | None = None,
                     start: str | None = None, end: str | None = None, limit: int = 40) -> dict:
        """Process data summarised per lot and station, with the tool changes of the stations it
        touches. Each record says whether its mean is outside the control band or the specification."""
        if lot is None and station is None:
            raise SystemProblem("Name a lot or a station.")
        if lot is not None:
            self.lot(lot)
        if station is not None:
            self.station(station)
        try:
            lo, hi = (moment(start) if start else None), (moment(end) if end else None)
        except ValueError:
            raise SystemProblem("Give times as 2026-11-05T06:00.")
        found = [r for r in self.records
                 if (lot is None or r["lot"] == lot) and (station is None or r["station"] == station)
                 and (lo is None or moment(r["end"]) >= lo) and (hi is None or moment(r["start"]) <= hi)]
        found.sort(key=lambda r: r["start"])
        cut = len(found) > limit
        found = found[:limit]
        out = []
        for r in found:
            limits = self.stations[r["station"]]["parameter"]
            band, spec = limits["control_band"], limits["spec"]
            out.append({**r, "outside_control_band": not band[0] <= r["mean"] <= band[1],
                        "outside_specification": not spec[0] <= r["mean"] <= spec[1]})
        stations = sorted({r["station"] for r in found})
        first = min((r["start"] for r in found), default=None)
        last = max((r["end"] for r in found), default=None)
        changes = [c for c in self.tool_changes if c["station"] in stations and first is not None
                   and moment(first) - timedelta(days=1) <= moment(c["at"]) <= moment(last) + timedelta(days=1)]
        return {"records": out, "limits": {s: self.stations[s]["parameter"] for s in stations},
                "tool_changes": changes, "cut_off_at": limit if cut else None,
                "note": "The control band is the station's normal range; the specification is the drawing limit. "
                        "A mean outside the control band and inside the specification passes inspection."}


class ERP:
    name = ERP_NAME

    def __init__(self, products: dict | None = None, shipments: dict | None = None):
        source = products or load("products.json")
        self.as_of = source["as_of"]
        self.products = source["products"]
        self.customers = source["customers"]
        self.shipments = (shipments or load("shipments.json"))["shipments"]
        self.by_lot: dict[str, list[dict]] = {}
        for shipment in self.shipments:
            self.by_lot.setdefault(shipment["lot"], []).append(shipment)

    def product(self, product_id: str) -> dict:
        if product_id not in self.products:
            raise SystemProblem(f"There is no product {product_id}.")
        return {"id": product_id, **self.products[product_id]}

    def shipments_of(self, lot_id: str) -> list[dict]:
        return list(self.by_lot.get(lot_id, []))


class Warehouse:
    name = WAREHOUSE_NAME

    def __init__(self, stock: dict | None = None):
        source = stock or load("stock.json")
        self.as_of = source["as_of"]
        self.positions = {lot: [dict(p) for p in rows] for lot, rows in source["positions"].items()}
        self.holds: list[dict] = []

    # -- reading ---------------------------------------------------------------
    def stock(self, lot_id: str) -> dict:
        if lot_id not in self.positions:
            raise SystemProblem(f"The warehouse knows no lot {lot_id}.")
        rows = self.positions[lot_id]
        hold = self.hold_on(lot_id)
        return {"lot": lot_id, "positions": rows,
                "qty_in_warehouse": sum(p["qty"] for p in rows if p["location"] == "warehouse"),
                "qty_in_transit": sum(p["qty"] for p in rows if p["location"] == "in_transit"),
                "qty_at_customer": sum(p["qty"] for p in rows if p["location"] == "at_customer"),
                "hold": hold["id"] if hold else None, "hold_status": hold["status"] if hold else "none"}

    def hold_on(self, lot_id: str) -> dict | None:
        """The hold that blocks this lot now, if any. A released hold blocks nothing."""
        return next((h for h in self.holds if h["lot"] == lot_id and h["status"] != "released"), None)

    def hold(self, hold_id: str) -> dict:
        found = next((h for h in self.holds if h["id"] == hold_id), None)
        if found is None:
            raise SystemProblem(f"There is no hold {hold_id}.")
        return found

    # -- the hold ----------------------------------------------------------------
    def place_hold(self, by: str, case: str, lot: str, reason: str, link: dict, price: dict,
                   placed_at: str, confirm_by: str | None, expires_at: str, action_type: str | None = None,
                   rung: str | None = None, evidence: str | None = None, needs_confirmation: bool = True) -> dict:
        qty = self.stock(lot)["qty_in_warehouse"]
        if qty <= 0:
            raise SystemProblem(f"No quantity of {lot} is in the warehouse; there is nothing to hold.")
        if self.hold_on(lot) is not None:
            raise SystemProblem(f"{lot} is already on hold ({self.hold_on(lot)['id']}).")
        hold = {"id": f"HOLD-{len(self.holds) + 1:03d}", "case": case, "lot": lot, "qty_held": qty, "placed_by": by,
                "reason": reason, "link_status": link["status"], "link": link, "price": price,
                "placed_at": placed_at, "confirm_by": confirm_by, "expires_at": expires_at,
                "status": "placed, awaiting confirmation" if needs_confirmation else "placed, no confirmation needed",
                "confirmed": None, "released": None,
                "action_type": action_type, "rung": rung, "evidence": evidence,
                "escalations": [], "checked": None}
        self.holds.append(hold)
        return hold

    def confirm(self, hold_id: str, by: str, reason: str, at: str) -> dict:
        hold = self.hold(hold_id)
        if hold["status"] == "released":
            raise SystemProblem(f"{hold_id} was released; there is nothing to confirm.")
        hold["confirmed"] = {"by": by, "reason": reason, "at": at}
        hold["status"] = "confirmed"
        return hold

    def release(self, hold_id: str, by: str, reason: str, at: str) -> dict:
        hold = self.hold(hold_id)
        if hold["status"] == "released":
            raise SystemProblem(f"{hold_id} is already released.")
        hold["released"] = {"by": by, "reason": reason, "at": at}
        hold["status"] = "released"
        return hold
