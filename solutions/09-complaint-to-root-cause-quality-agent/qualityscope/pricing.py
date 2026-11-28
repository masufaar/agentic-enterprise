"""The scope pricing tool: what a set of lots costs to contain, and what the lots left out could cost.

Fixed code, a tool, not an agent. Quantities come from the warehouse and the ERP,
rates from data/prices.json (every rate an assumption). The tool multiplies and adds.
It gives no probability of anything: the exposure of a lot left out is the price of
containing it later, after all of it has shipped, not an expected value.

Every euro figure that may appear in a hand-in or on the page comes from here.

For a set of lots (an option):
  stock value held       units in the warehouse at standard cost. Blocked, not spent:
                         shown beside the cost, not added to it.
  sorting                every unit, at the rate for where it is
  replacement            every unit that has left the warehouse, at standard cost
  freight                a return leg and a replacement leg per shipment that has left
  deliveries stopped     planned deliveries the hold would stop: their sales value is
                         shown as 'at stake'; the late-delivery penalty is added to the cost
  cost                   sorting + replacement + freight + late-delivery penalty

For the lots an option leaves out:
  exposure               each lot priced as contained later, once all of it has shipped:
                         every unit sorted at the customer and replaced, freight for at
                         least one shipment

Step by step (steps): the options in order of size, each against the next broader
one: which lots the broader one adds, what they cost more, and the exposure of
exactly those lots if the narrower option is chosen and the cause is wrong. The
exposure of an option then no longer grows with whatever the broadest option names.
Lots outside the broadest option are not priced, and the result says so.

A hold over time (hold_over_time): the cost per day, the cost so far (it keeps
running after the expiry, because nothing releases by itself) and the planned
deliveries of the lot that fall due while the hold stands.
"""
from . import load
from .systems import ERP, Shopfloor, SystemProblem, Warehouse, moment

LOCATIONS = ("warehouse", "in_transit", "at_customer")


def _euros(cents: int) -> int:
    return (cents + 50) // 100


def _cents(rate: float) -> int:
    return int(round(rate * 100))


class Pricing:
    def __init__(self, floor: Shopfloor | None = None, erp: ERP | None = None, warehouse: Warehouse | None = None,
                 rates: dict | None = None):
        self.floor = floor or Shopfloor()
        self.erp = erp or ERP()
        self.warehouse = warehouse or Warehouse()
        self.rates = rates if rates is not None else load("prices.json")

    # -- one lot ---------------------------------------------------------------
    def _facts(self, lot_id: str) -> dict:
        lot = self.floor.lot(lot_id)
        stock = self.warehouse.stock(lot_id)
        shipments = self.erp.shipments_of(lot_id)
        return {"lot": lot, "cost": self.erp.products[lot["product"]]["standard_cost_eur"],
                "qty": {"warehouse": stock["qty_in_warehouse"], "in_transit": stock["qty_in_transit"],
                        "at_customer": stock["qty_at_customer"]},
                "left": [s for s in shipments if s["status"] in ("in_transit", "delivered")],
                "planned": [s for s in shipments if s["status"] == "planned"]}

    def lot(self, lot_id: str) -> dict:
        """What containing this lot costs today, where it is."""
        f, r = self._facts(lot_id), self.rates
        qty, cost = f["qty"], f["cost"]
        shipped = qty["in_transit"] + qty["at_customer"]
        sorting = _euros(sum(qty[where] * _cents(r["sorting_eur_per_unit"][where]) for where in LOCATIONS))
        replacement = _euros(_cents(shipped * cost * r["replacement"]["share_of_shipped_units"]))
        freight = len(f["left"]) * r["freight_legs_per_shipment"] * r["freight_eur_per_leg"]
        at_stake = sum(s["sales_value_eur"] for s in f["planned"])
        penalty = _euros(_cents(at_stake * r["late_delivery_penalty_share"]))
        held = qty["warehouse"] * cost
        return {"lot": lot_id, "product": f["lot"]["product"], "qty": f["lot"]["qty"],
                "qty_in_warehouse": qty["warehouse"], "qty_in_transit": qty["in_transit"],
                "qty_at_customer": qty["at_customer"],
                "stock_value_held_eur": held, "sorting_eur": sorting, "replacement_eur": replacement,
                "freight_eur": freight, "deliveries_stopped": len(f["planned"]),
                "delivery_value_at_stake_eur": at_stake, "late_delivery_penalty_eur": penalty,
                "cost_eur": sorting + replacement + freight + penalty,
                "hold_cost_per_day_eur": _euros(_cents(held * r["hold_cost_share_per_day"]))}

    def exposure(self, lot_id: str) -> dict:
        """What this lot could cost if it is left out and the cause is wrong: contained later, all of it shipped."""
        f, r = self._facts(lot_id), self.rates
        units, cost = f["lot"]["qty"], f["cost"]
        sorting = _euros(units * _cents(r["sorting_eur_per_unit"]["at_customer"]))
        replacement = units * cost
        freight = max(1, len(f["left"]) + len(f["planned"])) * r["freight_legs_per_shipment"] * r["freight_eur_per_leg"]
        return {"lot": lot_id, "qty": units, "sorting_eur": sorting, "replacement_eur": replacement,
                "freight_eur": freight, "exposure_eur": sorting + replacement + freight}

    # -- a set of lots -----------------------------------------------------------
    def scope(self, lots: list[str], left_out: list[str] | None = None) -> dict:
        lots, left_out = self._clean(lots), self._clean(left_out or [])
        both = sorted(set(lots) & set(left_out))
        if both:
            raise SystemProblem(f"A lot is either in the scope or left out, not both: {', '.join(both)}.")
        rows = [self.lot(lot_id) for lot_id in lots]
        out = [self.exposure(lot_id) for lot_id in left_out]
        total = {key: sum(row[key] for row in rows) for key in (
            "stock_value_held_eur", "sorting_eur", "replacement_eur", "freight_eur", "deliveries_stopped",
            "delivery_value_at_stake_eur", "late_delivery_penalty_eur", "cost_eur", "hold_cost_per_day_eur")}
        return {"lots": rows, "lots_in_scope": len(rows), **total,
                "left_out": out, "lots_left_out": len(out), "exposure_if_the_cause_is_wrong_eur":
                    sum(row["exposure_eur"] for row in out),
                "note": "Rates are assumptions (data/prices.json). No probability is applied. Stock value held is "
                        "blocked, not spent, and is not part of the cost. Exposure is priced only for the lots "
                        "named as left out; a lot nobody names is not priced."}

    def options(self, options: dict[str, list[str]]) -> dict:
        """Several options at once. For each, the lots left out are the lots some other option names.
        'steps' shows the same options step by step, each against the next broader one."""
        if not isinstance(options, dict) or not options:
            raise SystemProblem("Give the options as name -> list of lots.")
        cleaned = {name: self._clean(lots) for name, lots in options.items()}
        named = sorted({lot for lots in cleaned.values() for lot in lots})
        return {"options": {name: self.scope(lots, [lot for lot in named if lot not in lots])
                            for name, lots in cleaned.items()},
                "lots_named_by_any_option": named,
                "steps": self.steps(cleaned),
                "note": "The broadest option leaves out none of the lots named here, so its exposure is zero by "
                        "construction. That does not mean nothing lies outside it. An option's exposure grows with "
                        "whatever the other options name; 'steps' shows each option against the next broader one."}

    def steps(self, options: dict[str, list[str]]) -> dict:
        """The exposure step by step: the options in order of size, each against the next broader one.

        For each step: the lots the broader option adds, what the broader option costs more, and the
        exposure of exactly the added lots (what choosing the narrower option leaves at risk, as far as
        the next option reaches). Lots outside the broadest option are not priced."""
        if not isinstance(options, dict) or not options:
            raise SystemProblem("Give the options as name -> list of lots.")
        cleaned = {name: self._clean(lots) for name, lots in options.items()}
        order = sorted(cleaned, key=lambda name: len(cleaned[name]))      # stable: equal sizes keep the given order
        priced = {name: self.scope(cleaned[name]) for name in order}
        steps = []
        for narrower, broader in zip(order, order[1:]):
            added = [lot for lot in cleaned[broader] if lot not in cleaned[narrower]]
            dropped = [lot for lot in cleaned[narrower] if lot not in cleaned[broader]]
            exposure = [self.exposure(lot) for lot in added]
            steps.append({
                "from": narrower, "to": broader, "lots_added": added, "lots_dropped": dropped,
                "pure_widening": not dropped,
                "extra_cost_eur": priced[broader]["cost_eur"] - priced[narrower]["cost_eur"],
                "extra_stock_value_held_eur": priced[broader]["stock_value_held_eur"]
                                              - priced[narrower]["stock_value_held_eur"],
                "extra_hold_cost_per_day_eur": priced[broader]["hold_cost_per_day_eur"]
                                               - priced[narrower]["hold_cost_per_day_eur"],
                "exposure_of_the_lots_added": exposure,
                "exposure_of_the_lots_added_eur": sum(row["exposure_eur"] for row in exposure),
                "reads": f"Choosing '{narrower}' instead of '{broader}' leaves {len(added)} lot(s) out"
                         + ("" if not dropped else f"; '{broader}' also drops {len(dropped)} lot(s) that "
                                                   f"'{narrower}' contains, so this step is not a pure widening")
                         + "."})
        broadest = order[-1]
        return {"order": order,
                "options": {name: {"lots_in_scope": priced[name]["lots_in_scope"], "cost_eur": priced[name]["cost_eur"],
                                   "stock_value_held_eur": priced[name]["stock_value_held_eur"],
                                   "hold_cost_per_day_eur": priced[name]["hold_cost_per_day_eur"]} for name in order},
                "steps": steps, "broadest": broadest,
                "outside_the_broadest": {
                    "priced": False,
                    "statement": f"Lots outside the broadest option ('{broadest}', "
                                 f"{priced[broadest]['lots_in_scope']} lots) are not priced. Its exposure is not "
                                 "zero; it is not known."},
                "note": "Rates are assumptions (data/prices.json). No probability is applied. Each step is priced "
                        "against the next broader option only, so naming a vast broad option does not change the "
                        "figures of the steps before it."}

    def hold(self, lot_id: str) -> dict:
        row = self.lot(lot_id)
        return {"stock_value_held_eur": row["stock_value_held_eur"],
                "hold_cost_per_day_eur": row["hold_cost_per_day_eur"],
                "deliveries_stopped": row["deliveries_stopped"],
                "late_delivery_penalty_eur": row["late_delivery_penalty_eur"]}

    def hold_over_time(self, lot_id: str, placed_at: str, at: str, expires_at: str | None = None) -> dict:
        """What a hold on this lot costs per day and so far, and which planned deliveries of the lot fall
        due while it stands. The cost keeps running after the expiry: nothing releases by itself. A day
        that has begun counts as a day."""
        f, r = self._facts(lot_id), self.rates
        held = f["qty"]["warehouse"] * f["cost"]
        per_day = _euros(_cents(held * r["hold_cost_share_per_day"]))
        start, now = moment(placed_at), moment(at)
        if now < start:
            raise SystemProblem("'at' is not before the hold was placed.")
        seconds = (now - start).total_seconds()
        days = int(-(-seconds // 86400))
        end = moment(expires_at) if expires_at else None

        def row(shipment: dict) -> dict:
            return {"delivery": shipment["delivery"], "customer": shipment["customer"], "due": shipment["due"],
                    "qty": shipment["qty"], "sales_value_at_stake_eur": shipment["sales_value_eur"],
                    "late_delivery_penalty_eur": _euros(_cents(shipment["sales_value_eur"]
                                                               * r["late_delivery_penalty_share"]))}
        planned = sorted((s for s in f["planned"] if s.get("due")), key=lambda s: s["due"])
        overdue = [row(s) for s in planned if moment(s["due"]) <= now]
        before_expiry = [row(s) for s in planned if now < moment(s["due"]) and (end is None or moment(s["due"]) <= end)]
        later = [row(s) for s in planned if end is not None and moment(s["due"]) > max(now, end)]
        return {"lot": lot_id, "stock_value_held_eur": held, "hold_cost_per_day_eur": per_day,
                "days_on_hold": days, "hold_cost_so_far_eur": per_day * days,
                "past_expiry": end is not None and now > end,
                "deliveries_already_due": overdue,
                "deliveries_due_before_expiry": before_expiry,
                "deliveries_due_after_expiry": later,
                "sales_value_at_stake_eur": sum(d["sales_value_at_stake_eur"] for d in overdue + before_expiry + later),
                "note": "The cost per day is a share of the stock value held (an assumption, data/prices.json). It "
                        "keeps running until a person releases the hold. A delivery listed here cannot leave "
                        "while the hold stands; its sales value is at stake, not lost."}

    def _clean(self, lots) -> list[str]:
        if not isinstance(lots, (list, tuple)) or not all(isinstance(lot, str) for lot in lots):
            raise SystemProblem("Give lots as a list of lot numbers.")
        unique = list(dict.fromkeys(lots))
        for lot_id in unique:
            self.floor.lot(lot_id)
        return unique


def amounts(priced) -> set[int]:
    """Every euro figure in a pricing result: the only figures a hand-in may use."""
    found: set[int] = set()
    if isinstance(priced, dict):
        for key, value in priced.items():
            if key.endswith("_eur") and type(value) is int:
                found.add(value)
            else:
                found |= amounts(value)
    elif isinstance(priced, (list, tuple)):
        for item in priced:
            found |= amounts(item)
    return found
