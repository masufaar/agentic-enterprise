"""The page for the Head of Quality Assurance, and the record of what it showed.

One page, a fixed frame, eight sections, always in this order:

  1. The complaint, in two lines
  2. The scope options by lot, priced, with the exposure of the lots left out
  3. Genealogy gaps, lot by lot
  4. Holds in place
  5. The challenger's counter-argument
  6. What nobody knows, and the one check
  7. What needs your signature
  8. The record

Fixed code puts the page together. The agents' words appear only as quotations.
Every euro figure in the frame is worked out here by the pricing tool from the
lots the proposals name; none is taken from an agent's text or from a proposer's
own figure. Every link status in the frame is the genealogy tool's. Whether a
complaint is tied to its lot is the ERP's word. The holds are the warehouse's own
record.

The record: a hash of sections 1 to 7 as shown, the time, the model behind each
agent, the briefing version, the source of each proposal. Signing is a person's
command, not an agent tool (sign, below): it checks that the page file is still
the page the record was built for, and writes what was signed beside it.

Stated plainly: the blueprint does not authenticate the person, and a signature
is recorded, not carried out in the warehouse stand-in (which lives for one
session). In a company both sit behind the warehouse system's own sign-in.
"""
import hashlib
import json
from pathlib import Path

from harness import page as frame

from . import DECIDER, INFERRED, INVESTIGATOR, MISSING, VERIFIED
from . import checks
from .commands import NotAccepted

RECORD_HEADING = "## 8. The record"
NO_HAND_IN = "The Traceability Investigator handed in no proposal in this session."


def said(text: str) -> list[str]:
    """An agent's or a proposer's words, shown as a quotation and as plain text: a line that would start a
    heading, a list, a table or a rule is escaped, and so is every table bar, so that words inside a
    quotation cannot imitate the page's own frame."""
    lines = []
    for line in (text or "").splitlines():
        line = line.strip().replace("|", "\\|")
        if not line:
            continue
        if line[0] in "#>-*=+`_~" or line[:1].isdigit() and line.lstrip("0123456789")[:1] in ".)":
            line = "\\" + line
        lines.append(f"> {line}")
    return lines or ["> (nothing written)"]


def eur(amount: int) -> str:
    return f"EUR {amount:,}"


def _where(stock: dict) -> str:
    parts = [f"{stock[key]} {label}" for key, label in (("qty_in_warehouse", "in the warehouse"),
                                                        ("qty_in_transit", "in transit"),
                                                        ("qty_at_customer", "at the customer")) if stock[key]]
    return ", ".join(parts) or "nothing recorded"


# -- the facts of the page: everything here is read from the systems by fixed code ----------------------
def facts(session, at: str) -> dict:
    door, case_id, note = session.door, session.case_id, session.hand_in
    case = door.cases[case_id]
    complaints = [{**{k: c[k] for k in ("id", "received", "customer", "product", "delivery", "lot",
                                         "defect_as_described_by_customer")},
                   "part_class": door.erp.products[c["product"]].get("part_class", "standard"),
                   "tied_by_recorded_delivery": door.complaint_is_tied(c["id"])}
                  for c in (door.quality.complaint(i) for i in case["complaints"])]
    options = {name: [e["lot"] for e in note["options"][name]["lots"]] for name in checks.OPTION_NAMES} if note else {}
    priced = door.pricing.options(options) if options else None
    suite = None
    if session.suite is not None:
        shown = checks.proposal_for_page(session.suite, case, door.floor.lots, door.pricing)
        suite = {"shown": shown, "basis": session.suite.get("basis"),
                 "containment_suggestion": session.suite.get("containment_suggestion")}
    challenges = []
    for c in session.challenges:
        lots = [e["lot"] for e in c["alternative"]["lots"]]
        under = (options.get(note["recommended_option"], []) if c["against"] == "investigator" and note
                 else [r["lot"] for r in suite["shown"]["lots"]] if suite else [])
        challenges.append({**c, "priced": door.pricing.scope(lots), "scope_under_challenge": under,
                           "priced_scope_under_challenge": door.pricing.scope(under) if under else None,
                           "adds": [l for l in lots if l not in under], "drops": [l for l in under if l not in lots]})
    # every lot any proposal names, with the tool's status for the route the proposal states
    routes: dict[tuple[str, str], dict] = {}
    if note:
        for name in checks.OPTION_NAMES:
            for e in note["options"][name]["lots"]:
                routes.setdefault((e["lot"], e["via"]), {"stated_by": set()})["stated_by"].add("investigator")
    for c in session.challenges:
        for e in c["alternative"]["lots"]:
            routes.setdefault((e["lot"], e["via"]), {"stated_by": set()})["stated_by"].add("challenger")
    if suite:
        for r in suite["shown"]["lots"]:
            routes.setdefault((r["lot"], r["via"]), {"stated_by": set()})["stated_by"].add("suite")
    links = []
    for (lot, via), who in sorted(routes.items()):
        stock = door.warehouse.stock(lot)
        links.append({"lot": lot, "via": via, "status": case["walked"].get((lot, via)) or checks.NO_LINK,
                      "named_by": sorted(who["stated_by"]), "where": _where(stock),
                      "qty_in_warehouse": stock["qty_in_warehouse"], "hold": stock["hold"],
                      "in_options": [n for n in checks.OPTION_NAMES if lot in options.get(n, [])],
                      "contain_now_eur": door.pricing.lot(lot)["cost_eur"],
                      "exposure_if_left_out_eur": door.pricing.exposure(lot)["exposure_eur"]})
    recommended = options.get(note["recommended_option"], []) if note else []
    waiting = [dict(r) for r in session.desk.waiting(case_id)]
    proposed = {r["lot"] for r in waiting}
    missing_free = [{"lot": r["lot"], "via": r["via"], "qty_in_warehouse": r["qty_in_warehouse"],
                     "stock_value_eur": door.pricing.hold(r["lot"])["stock_value_held_eur"],
                     "on_record": r["lot"] in proposed}
                    for r in links if r["status"] == MISSING and r["qty_in_warehouse"] > 0 and not r["hold"]]
    holds = session.desk.standing(at, case_id)
    by_hold = {h["hold"]: h for h in holds}
    return {
        "scenario": session.name, "title": session.scenario["title"], "question": session.scenario["question"],
        "case": case_id, "decides": DECIDER, "as_of": at, "started_at": session.scenario["now"],
        "systems": {"quality": door.quality.name, "assistant": door.quality.assistant.name,
                    "shopfloor": door.floor.name, "erp": door.erp.name, "warehouse": door.warehouse.name},
        "briefing_version": session.briefing["version"],
        "limits": {k: v for k, v in session.ladder_config["hold_limits"].items() if not k.startswith("_")},
        "complaints": complaints, "hand_in": note, "first_judgement": session.first_judgement,
        "options": options, "priced": priced, "suite": suite, "challenges": challenges, "links": links,
        "holds": holds, "waiting": waiting, "missing_free": missing_free,
        "release_proposals": [{**p, "lot": by_hold[p["hold"]]["lot"], "status": by_hold[p["hold"]]["status"]}
                              for p in (note["release_proposals"] if note else []) if p["hold"] in by_hold],
        "release_candidates": session.desk.release_candidates(case_id, recommended) if note else [],
        "shipped_in_scope": [{"lot": lot, "where": where} for lot, where in dict.fromkeys(
            (r["lot"], r["where"]) for r in links if r["lot"] in recommended
            and ("in transit" in r["where"] or "at the customer" in r["where"]))],
        "set_by_the_scenario": [h["lot"] for h in (session.scenario.get("standing") or {}).get("holds", [])],
        "summary": session.desk.summary(case_id),
        "ladder": [{"type": row["type"], "rung": session.rungs.names[row["level"]], "waits_for": row["waits_for"],
                    "cases": row["cases_since_last_move"]} for row in session.rungs.table()],
        "draft_8d": door.quality.drafts.get(case["complaints"][0]),
        "refused_holds": session.refused_holds}


# -- the eight sections -----------------------------------------------------------------------------------
def _complaints(r: dict) -> list[str]:
    lines = []
    for c in r["complaints"]:
        tied = ("tied to its lot by a recorded delivery: yes" if c["tied_by_recorded_delivery"] else
                "tied to its lot by a recorded delivery: NO (the ERP records no such delivery for that lot; no agent "
                "holds anything on this complaint's word)")
        lines.append(f"**{c['id']}**, received {c['received']} from customer {c['customer']}: product {c['product']} "
                     f"({c['part_class'].replace('_', ' ')} part), delivery {c['delivery']}, lot {c['lot']}; {tied}. "
                     "Read from the ERP, not from the complaint.")
        lines += ["The defect as described by the customer:"] + said(c["defect_as_described_by_customer"]) + [""]
    return lines[:-1]


def _head(r: dict) -> list[str]:
    """Ten lines at the top, built by fixed code from the same facts as the sections below. No agent wrote them."""
    note, priced = r["hand_in"], r["priced"]
    lines = [f"- **To decide:** which lots to contain for case {r['case']}. Decider: the {r['decides']}."]
    if note is not None:
        rec = priced["options"][note["recommended_option"]]
        lo = min(o["cost_eur"] for o in priced["options"].values())
        hi = max(o["cost_eur"] for o in priced["options"].values())
        lines += [f"- **The investigator recommends** the {note['recommended_option']} option: {rec['lots_in_scope']} lots, "
                  f"{eur(rec['cost_eur'])} to contain. The three options range from {eur(lo)} to {eur(hi)} (section 2).",
                  f"- **Outside the broadest option:** {priced['steps']['outside_the_broadest']['statement']}"]
    else:
        lines.append("- **The investigator handed in no scope options** (section 2).")
    if r["suite"]:
        o = r["suite"]["shown"]["priced_by_the_pricing_tool"]
        lines.append(f"- **The suite's own agent proposes** {o['lots_in_scope']} lots, {eur(o['cost_eur'])} to contain, "
                     "priced here by the same tool (section 2).")
    for c in r["challenges"]:
        lines.append(f"- **The challenger, against the {c['source']}:** an alternative of {len(c['alternative']['lots'])} "
                     f"lots, {eur(c['priced']['cost_eur'])} to contain; it adds {len(c['adds'])} and drops "
                     f"{len(c['drops'])} lot(s) (section 5).")
    counts = {k: sum(1 for row in r["links"] if row["status"] == k) for k in (VERIFIED, INFERRED, MISSING, checks.NO_LINK)}
    lines.append("- **What rests on a guess:** of the lot routes named on this page, "
                 + ", ".join(f"{n} {k}" for k, n in counts.items() if n) + " (section 3).")
    awaiting = [h for h in r["holds"] if h["waits_for_confirmation"]]
    lines.append(f"- **Already blocked:** {len(r['holds'])} hold(s), {len(awaiting)} waiting for your confirmation, "
                 "the value of the stock held and the cost per day in section 4. Nothing releases by itself.")
    lines.append(f"- **Needs your signature:** the scope, {len(awaiting)} hold confirmation(s), "
                 f"{len(r['release_proposals'])} release proposal(s) (section 7). The record of this page is section 8.")
    return lines


def _options(r: dict) -> list[str]:
    note, priced = r["hand_in"], r["priced"]
    if note is None:
        lines = [NO_HAND_IN, ""]
    else:
        lines = ["| Option | Lots | Cost to contain | Stock value held | Hold cost per day | Deliveries stopped | Source |",
                 "|---|---|---|---|---|---|---|"]
        for name in priced["steps"]["order"]:
            o = priced["options"][name]
            mark = " (recommended by the investigator)" if name == note["recommended_option"] else ""
            lines.append(f"| {name}{mark} | {o['lots_in_scope']} | {eur(o['cost_eur'])} | "
                         f"{eur(o['stock_value_held_eur'])} | {eur(o['hold_cost_per_day_eur'])} | "
                         f"{o['deliveries_stopped']} | Traceability Investigator (agent) |")
    if r["suite"]:
        s = r["suite"]["shown"]
        o = s["priced_by_the_pricing_tool"]
        if note is None:
            lines += ["| Option | Lots | Cost to contain | Stock value held | Hold cost per day | Deliveries stopped | Source |",
                      "|---|---|---|---|---|---|---|"]
        lines.append(f"| suite proposal | {o['lots_in_scope']} | {eur(o['cost_eur'])} | {eur(o['stock_value_held_eur'])} "
                     f"| {eur(o['hold_cost_per_day_eur'])} | {o['deliveries_stopped']} | {r['systems']['assistant']} "
                     "(the quality suite's own agent) |")
    lines += ["", "Every figure above is the pricing tool's, at the assumed rates of `data/prices.json`. Stock value "
              "held is blocked, not spent, and is not part of the cost. No probability is applied anywhere."]
    if r["suite"] and r["suite"]["shown"]["proposer_figures_discarded"]:
        lines.append(f"The suite proposal carried its own cost figure; it was discarded and is not shown. The suite "
                     "proposal's row is priced by the same tool as the others.")
    if note is not None:
        lines += ["", "What each step to a broader option costs, and what choosing the narrower one leaves out:", "",
                  "| Step | Lots the narrower option leaves out | The broader option costs more | Exposure of the lots "
                  "left out, if the cause is wrong |", "|---|---|---|---|"]
        for step in priced["steps"]["steps"]:
            dropped = (f" (the broader option also drops {', '.join(step['lots_dropped'])})"
                       if step["lots_dropped"] else "")
            lines.append(f"| {step['from']} against {step['to']} | {', '.join(step['lots_added']) or 'none'}{dropped} | "
                         f"{eur(step['extra_cost_eur'])} | {eur(step['exposure_of_the_lots_added_eur'])} |")
        lines += [f"| outside {priced['steps']['broadest']} | not known | not priced | not priced |", "",
                  "The pricing tool's own statement: " + priced["steps"]["outside_the_broadest"]["statement"], ""]
    names = [n for n in checks.OPTION_NAMES if n in r["options"]]
    suite_lots = {row["lot"] for row in r["suite"]["shown"]["lots"]} if r["suite"] else set()
    lines += ["By lot:", "", "| Lot | Where it is | " + " | ".join(names) + (" | suite |" if r["suite"] else " |")
              + " Cost to contain now | Exposure if left out |", "|---|---|" + "---|" * (len(names) + bool(r["suite"])) + "---|---|"]
    seen = set()
    for row in r["links"]:
        if row["lot"] in seen or not (row["in_options"] or row["lot"] in suite_lots):
            continue
        seen.add(row["lot"])
        cells = ["yes" if n in row["in_options"] else "left out" for n in names]
        if r["suite"]:
            cells.append("yes" if row["lot"] in suite_lots else "left out")
        lines.append(f"| {row['lot']} | {row['where']} | " + " | ".join(cells)
                     + f" | {eur(row['contain_now_eur'])} | {eur(row['exposure_if_left_out_eur'])} |")
    if note is not None:
        stance = note["stance"]
        lines += ["", f"The investigator's cause ({note['cause_kind'].replace('_', ' ')}):"] + said(note["cause"])
        for name in names:
            lines += [f"What the {name} option rests on, in the investigator's words:"] + said(note["options"][name]["text"])
        lines += [f"The investigator's recommendation (the {note['recommended_option']} option):"] + said(note["recommendation"])
        lines.append(f"The briefing's stance on inferred links for {stance['part_class'].replace('_', ' ')} parts: "
                     f"{stance['stance'].replace('_', ' ')}.")
        if note["deviation_from_stance"]:
            lines += ["The recommendation is narrower than the stance asks for. The investigator's reason:"] \
                     + said(note["deviation_from_stance"])
        if r["first_judgement"] is not None:
            first = r["first_judgement"]
            lines += ["", f"Before the second complaint arrived, the investigator's judgement was the "
                          f"{first['recommended_option']} option of that moment "
                          f"({', '.join(e['lot'] for e in first['options'][first['recommended_option']]['lots'])}; "
                          f"cause: {first['cause_kind'].replace('_', ' ')}). What changed, in its words:"] \
                     + said(note["what_changed"])
    if r["suite"]:
        s = r["suite"]
        lines += ["", f"The suite proposal ({r['systems']['assistant']}), its suggested cause and containment, as "
                      "it wrote them:"] + said(f"{s['shown']['suggested_cause']} {s['containment_suggestion'] or ''}")
        lines += ["What it was written from, by its own statement:"] + said(s["basis"] or "")
        lines.append("A proposal is data. It carries no authority: no hold follows from it by itself.")
    return lines


def _links(r: dict) -> list[str]:
    if not r["links"]:
        return ["No proposal names a lot."]
    counts = {s: sum(row["status"] == s for row in r["links"]) for s in (VERIFIED, INFERRED, MISSING)}
    lines = [f"Verified: a recorded booking. Inferred: no booking, derived from a shared bin. Missing: no booking where "
             f"one is expected; the lot can be neither tied nor cleared. Of the {len(r['links'])} lot routes named: "
             f"{counts[VERIFIED]} verified, {counts[INFERRED]} inferred, {counts[MISSING]} missing. Each status is the "
             "genealogy tool's; a hand-in that states another is not accepted.", "",
             "| Lot | Reached through | Link status (genealogy tool) | Named by | Stated by the suite proposer |",
             "|---|---|---|---|---|"]
    suite = {row["lot"]: row["stated_by_the_proposer"] for row in r["suite"]["shown"]["lots"]} if r["suite"] else {}
    for row in r["links"]:
        status = row["status"].upper() if row["status"] in (INFERRED, MISSING) else row["status"]
        lines.append(f"| {row['lot']} | {row['via']} | {status} | {', '.join(row['named_by'])} | "
                     f"{suite.get(row['lot'], 'not named by it') if r['suite'] else 'no suite proposal'} |")
    if r["suite"]:
        for text in r["suite"]["shown"]["notes"]:
            lines += ["", text]
    return lines


def _holds(r: dict) -> list[str]:
    limits = r["limits"]
    rule = (f"Rule in force (assumptions, `data/ladder.json`): an agent holds at most {limits['lots_per_case_at_most']} "
            f"lots and {eur(limits['stock_value_eur_per_case_at_most'])} of stock value per case"
            + (f", and {limits['lots_per_day_at_most']} lots and {eur(limits['stock_value_eur_per_day_at_most'])} per "
               "day across all cases" if limits.get("lots_per_day_at_most") is not None else "")
            + "; the value limits are replaced by the company's own authority limit. Nothing releases by itself.")
    if not r["holds"]:
        return ["No hold is in place in this case.", "", rule]
    lines = ["| Hold | Lot | Placed by | Link | Status | Stock value held | Cost per day | So far | Confirm by | "
             "Review due | Deliveries waiting |", "|---|---|---|---|---|---|---|---|---|---|---|"]
    for h in r["holds"]:
        confirm = ("not needed" if not h["confirm_by"] else "confirmed" if h["status"] == "confirmed" else
                   f"MISSED ({h['confirm_by']}), escalated to you" if h["confirmation_missed"] else h["confirm_by"])
        review = (f"EXPIRED ({h['expires_at']}), still blocked, day {h['days_on_hold']}" if h["expired"]
                  else h["expires_at"])
        due = h["deliveries_already_due"] + h["deliveries_due_before_expiry"] + h["deliveries_due_after_expiry"]
        waiting = "; ".join(f"{d['delivery']} due {d['due']}, {eur(d['sales_value_at_stake_eur'])} at stake"
                            for d in due) or "none"
        by = "the investigator (agent)" if h["placed_by"] == INVESTIGATOR else h["placed_by"]
        lines.append(f"| {h['hold']} | {h['lot']} | {by} | {h['link_status']} through {h['reached_through']} | "
                     f"{h['status']} | {eur(h['stock_value_held_eur'])} | {eur(h['hold_cost_per_day_eur'])} | "
                     f"{eur(h['hold_cost_so_far_eur'])} | {confirm} | {review} | {waiting} |")
    awaiting = [h["hold"] for h in r["holds"] if h["waits_for_confirmation"]]
    lines += ["", (f"Waiting for your confirmation: {', '.join(awaiting)}." if awaiting else
                   "No hold waits for your confirmation."),
              "'Review due' is the hold's expiry: at that time the hold escalates to you and the lot stays blocked. " + rule]
    if r["set_by_the_scenario"]:
        lines.append(f"The holds on {', '.join(r['set_by_the_scenario'])} are the scenario's stated starting point: "
                     "fixed code placed them through the same gate, under the investigator's identity, and they do "
                     "not count on the autonomy ladder.")
    for refusal in r["refused_holds"]:
        lines.append(f"Refused on the way (rule {refusal['rule']}), lot {refusal['lot']}: {refusal['reason']}")
    return lines


def _challenger(r: dict) -> list[str]:
    if not r["challenges"]:
        return ["The Scope Challenger handed in no counter-argument in this session."]
    lines = []
    for c in r["challenges"]:
        p, under = c["priced"], c["priced_scope_under_challenge"]
        lines += [f"**Against the proposal of the {c['source']}.** The challenger's counter-argument:"]
        lines += said(c["counter_argument"])
        name = " ".join(c["alternative"]["name"].split())[:90].replace("|", "/")
        lines.append(f"Its alternative scope (named by the challenger \"{name}\"): {p['lots_in_scope']} lots "
                     f"({', '.join(e['lot'] for e in c['alternative']['lots'])}). Priced by the pricing tool: cost "
                     f"{eur(p['cost_eur'])}, stock value held {eur(p['stock_value_held_eur'])}, "
                     f"{eur(p['hold_cost_per_day_eur'])} per day on hold."
                     + (f" The scope under challenge: {under['lots_in_scope']} lots, cost {eur(under['cost_eur'])}."
                        if under else "")
                     + (f" It adds {', '.join(c['adds'])}." if c["adds"] else "")
                     + (f" It drops {', '.join(c['drops'])}." if c["drops"] else ""))
        if c["alternative"]["text"]:
            lines += ["What the alternative rests on, in the challenger's words:"] + said(c["alternative"]["text"])
        if c["reach_of_the_broad_option"]:
            lines += ["On the reach of the broadest option:"] + said(c["reach_of_the_broad_option"])
        lines.append("")
    lines.append("The challenger has its own registry card and no tool that changes anything. It runs on the model "
                 "named in the record; this is independence of role and tools, not necessarily of model.")
    return lines


def _unknown(r: dict) -> list[str]:
    lines = []
    if r["hand_in"]:
        lines += ["The investigator, on what is not known:"] + said(r["hand_in"]["unknowns"])
    for c in r["challenges"]:
        if c["unknowns"]:
            lines += [f"The challenger (against the {c['source']}), on what is not known:"] + said(c["unknowns"])
    gaps = [row for row in r["links"] if row["status"] in (INFERRED, MISSING, checks.NO_LINK)]
    lines.append("From the systems, not from an agent:")
    lines += [f"- Lot {row['lot']} through {row['via']}: {row['status']}." for row in gaps] or \
             ["- Every lot route named on this page rests on a recorded booking."]
    if r["priced"]:
        lines.append("- " + r["priced"]["steps"]["outside_the_broadest"]["statement"])
    for c in r["challenges"]:
        lines += [f"The one check that would settle it, as the challenger names it (against the {c['source']}):"] \
                 + said(c["settling_check"])
    return lines


def _signature(r: dict) -> list[str]:
    note = r["hand_in"]
    lines = ["Nothing below happens without you. No agent can do any of it."]
    lines.append("- **The scope.** " + (
        "One of: " + "; ".join(f"{n} ({len(r['options'][n])} lots)" for n in checks.OPTION_NAMES if n in r["options"])
        + "".join(f"; the challenger's alternative against the {c['source']} ({c['priced']['lots_in_scope']} lots)"
                  for c in r["challenges"])
        + (f"; the suite proposal ({len(r['suite']['shown']['lots'])} lots)" if r["suite"] else "") + "."
        if note else NO_HAND_IN))
    awaiting = [h for h in r["holds"] if h["waits_for_confirmation"]]
    for h in awaiting:
        lines.append(f"- **Confirm or release hold {h['hold']}** on lot {h['lot']} ({h['link_status']} link through "
                     f"{h['reached_through']}), {eur(h['stock_value_held_eur'])} of stock, by {h['confirm_by']}.")
    for w in r["waiting"]:
        if w["kind"] == "hold_proposal":
            lines.append(f"- **Hold proposal {w['id']}**: lot {w['lot']} ({w['link_status']} link through {w['via']}), "
                         f"{w['qty_in_warehouse']} units, {eur(w['price']['stock_value_held_eur'])} of stock. Not held. "
                         f"A hold would stop {w['price']['deliveries_stopped']} delivery(ies), late-delivery penalty "
                         f"{eur(w['price']['late_delivery_penalty_eur'])}. Sign it (the hold is placed in your name) "
                         "or decline it.")
    for m in r["missing_free"]:
        lines.append(f"- **In the warehouse, link missing, not held**: lot {m['lot']} ({m['qty_in_warehouse']} units, "
                     f"{eur(m['stock_value_eur'])} of stock) can be neither tied to {m['via']} nor cleared of it. No "
                     "agent may hold it. It can ship unless you hold it.")
    proposed = {p["hold"] for p in r["release_proposals"]}
    for p in r["release_proposals"]:
        lines += [f"- **Release proposed for hold {p['hold']}** on lot {p['lot']} ({p['status']}). The lot stays "
                  "blocked until you release it. The investigator's reason:"] + ["  " + q for q in said(p["reason"])]
    for c in r["release_candidates"]:
        if c["hold"] not in proposed:
            lines.append(f"- **Hold {c['hold']} on lot {c['lot']} is outside the recommended scope** and no release "
                         "was proposed for it. It stays blocked until you release it.")
    if r["shipped_in_scope"]:
        lines.append("- **Lots of the recommended scope that have left the warehouse** (any action on them is yours "
                     "alone): " + "; ".join(f"{s['lot']} ({s['where']})" for s in r["shipped_in_scope"]) + ".")
    if note:
        d4 = note["eight_d"]["d4_root_cause"]
        lines.append(f"- **The 8D draft** (D1 to D4 drafted, D5 to D8 open for people; a draft in the quality system, "
                     f"not released). Cause status, from the field: {d4['status']}"
                     + (f", evidence cited: {', '.join(d4['evidence'])}" if d4["evidence"] else ", no evidence item cited")
                     + ". D4 in the investigator's words:")
        lines += ["  " + q for q in said(d4["text"])]
        if note["customer_draft"]:
            lines += ["- **A draft message to the customer.** Drafted, not sent; no agent can send it:"] \
                     + ["  " + q for q in said(note["customer_draft"])]
        if note["handover"]:
            lines += ["- **Hand-over line** (to maintenance or supply chain; a line on this page, not a call into "
                      "another system):"] + ["  " + q for q in said(note["handover"])]
    return lines


def body_hash(text: str) -> str:
    """The hash of the page as shown: everything before the record section."""
    return hashlib.sha256((text.split("\n" + RECORD_HEADING + "\n")[0] + "\n").encode("utf-8")).hexdigest()


def page(r: dict) -> tuple[str, dict]:
    """The page as text, and its record as data."""
    scripted = any(m.startswith("scripted") for m in r["models"].values())
    lines = [
        "# Complaint scope: which lots, at what price, and what is not known", "",
        f"For the {r['decides']}. Case {r['case']}: {r['title']}. As of {r['as_of']} (simulated time). All data is "
        f"synthetic (Halden Industrial). The quality system ({r['systems']['quality']}), the shop-floor system "
        f"({r['systems']['shopfloor']}), the ERP ({r['systems']['erp']}) and the warehouse system "
        f"({r['systems']['warehouse']}) are stand-ins under invented vendor names; no real system is connected.", "",
        *(["**This page was produced with prepared replies in place of a model. It shows the fixed code around the "
           "agents working: the tools, the gate, the hand-in checks, the frame and the record. It proves nothing "
           "about a model.**", ""] if scripted else []),
        f"**The question:** {r['question']}", "",
        "## At a glance", "", "Built by fixed code from the sections below; no agent wrote these lines.", "", *_head(r), "",
        "## 1. The complaint", "", *_complaints(r), "",
        "## 2. The scope options, by lot and priced", "", *_options(r), "",
        "## 3. Genealogy gaps, lot by lot", "", *_links(r), "",
        "## 4. Holds in place", "", *_holds(r), "",
        "## 5. The challenger's counter-argument", "", *_challenger(r), "",
        "## 6. What nobody knows, and the one check", "", *_unknown(r), "",
        "## 7. What needs your signature", "", *_signature(r), ""]
    shown = "\n".join(lines) + "\n"
    digest = hashlib.sha256(shown.encode("utf-8")).hexdigest()
    sources = []
    if r["hand_in"]:
        sources.append({"proposal": "three scope options and the 8D draft", "source": "Traceability Investigator",
                        "kind": "agent, registry card quality-traceability", "model": r["models"].get(INVESTIGATOR)})
    for c in r["challenges"]:
        sources.append({"proposal": f"counter-argument and alternative against the {c['source']}",
                        "source": "Scope Challenger", "kind": "agent, registry card quality-challenger",
                        "model": r["models"].get(f"quality-challenger against {c['against']}")})
    if r["suite"]:
        sources.append({"proposal": "suite proposal", "source": r["systems"]["assistant"],
                        "kind": "the quality suite's own agent: here a stand-in that returns a prepared proposal from "
                                "a file; it is no language model", "model": None})
    score, rungs = r["score"], {row["type"]: row["rung"] for row in r["ladder"]}
    record = {
        "record_of": "the page as built", "page_sha256": digest,
        "hash_covers": "the heading and sections 1 to 7, as text, UTF-8, everything before the record section",
        "case": r["case"], "scenario": r["scenario"], "as_of": r["as_of"], "time_is": "simulated (the scenario's clock)",
        "prepared_replies_not_a_model": scripted, "models": r["models"], "briefing_version": r["briefing_version"],
        "ladder_rungs": rungs, "proposal_sources": sources,
        "options": r["options"], "recommended_option": r["hand_in"]["recommended_option"] if r["hand_in"] else None,
        "challenger_alternatives": [{"against": c["against"], "lots": [e["lot"] for e in c["alternative"]["lots"]]}
                                    for c in r["challenges"]],
        "suite_proposal_lots": [row["lot"] for row in r["suite"]["shown"]["lots"]] if r["suite"] else None,
        "holds_in_place": [h["hold"] for h in r["holds"]],
        "holds_awaiting_confirmation": [h["hold"] for h in r["holds"] if h["waits_for_confirmation"]],
        "proposals_waiting": [w["id"] for w in r["waiting"] if w["kind"] == "hold_proposal"],
        "release_proposals": [p["hold"] for p in r["release_proposals"]],
        "hand_ins_handed_back": len(r["handed_back"]), "audit": r["audit"], "tokens": r["tokens"],
        "signed": None}
    lines += [
        RECORD_HEADING, "",
        f"- Page hash (SHA-256 of everything above this section): `{digest}`.",
        f"- Time: {r['as_of']}, simulated: the scenario's clock, not the wall clock.",
        "- Model behind each agent: " + ("; ".join(f"{agent}: {model}" for agent, model in r["models"].items())
                                         or "no agent ran") + ".",
        f"- Company briefing version: {r['briefing_version']}. Ladder rungs in force: "
        + "; ".join(f"{t.replace('_', ' ')}: {rung}" for t, rung in rungs.items()) + ".",
        "- Source of each proposal: " + ("; ".join(f"{s['proposal']}: {s['source']} ({s['kind']})" for s in sources)
                                         or "none") + ".",
        frame.agent_turns(r["runs"]) if r["runs"] else "- No agent ran.",
        f"- {frame.tokens(r['tokens'])}",
        f"- Hand-ins the fixed code did not accept and handed back for correction: {len(r['handed_back'])}.",
        f"- The Control Tower recorded {r['audit']['records']} steps up to this page; {r['audit']['chain']}.",
        f"- Checked afterwards against the answer key, which no agent was shown: {score['agreed']} of "
        f"{score['compared']} checks agree."
        + "".join(f" Differs: {row['check']}." for row in score["rows"] if not row["ok"]),
        "- What was signed: nothing yet. Signing is a person's command (`python -m qualityscope sign`), not an agent "
        "tool. It checks that this page is unchanged and writes what was signed, by whom, when and why, beside it.", ""]
    return "\n".join(lines), record


# -- the person's command: signing -------------------------------------------------------------------------
def _canonical(data: dict) -> str:
    return json.dumps(data, sort_keys=True, ensure_ascii=False, separators=(",", ":"))


def sign(record_path: Path, page_path: Path, by: str, reason: str, at: str, scope: str | None = None,
         confirm: list[str] | None = None, release: list[str] | None = None, hold: list[str] | None = None,
         decline: list[str] | None = None, out_path: Path | None = None) -> dict:
    """The Head of Quality Assurance signs what the page put in front of them. Run by a person; no agent has a
    tool for it. Refused if the page file is no longer the page the record was built for."""
    if by != DECIDER:
        raise NotAccepted(f"Only the {DECIDER} signs the page; '{by}' is not that role.")
    if not (reason or "").strip():
        raise NotAccepted("A signature is recorded with its reason.")
    record_path, page_path = Path(record_path), Path(page_path)
    record = json.loads(record_path.read_text(encoding="utf-8"))
    if record.get("signed") is not None:
        raise NotAccepted("This record is already signed. A signed record is not signed again; build a new page.")
    text = page_path.read_text(encoding="utf-8")
    if body_hash(text) != record["page_sha256"] or f"`{record['page_sha256']}`" not in text:
        raise NotAccepted("The page file is not the page this record was built for: its hash differs. Nothing was "
                          "signed. Build the page again and sign that one.")
    confirm, release, hold, decline = (list(x or []) for x in (confirm, release, hold, decline))
    names = list(record["options"]) + [f"alternative:{a['against']}" for a in record["challenger_alternatives"]] \
        + (["suite"] if record["suite_proposal_lots"] is not None else [])
    if scope is not None and scope not in names:
        raise NotAccepted(f"'{scope}' is not a scope on this page. The page shows: {', '.join(names) or 'none'}.")
    for given, shown, what in ((confirm, record["holds_awaiting_confirmation"], "a hold awaiting confirmation"),
                               (release, record["holds_in_place"], "a hold in place"),
                               (hold + decline, record["proposals_waiting"], "a proposal waiting for a signature")):
        for item in given:
            if item not in shown:
                raise NotAccepted(f"'{item}' is not {what} on this page.")
    if set(hold) & set(decline) or set(confirm) & set(release):
        raise NotAccepted("The same item cannot be signed both ways.")
    if scope is None and not (confirm or release or hold or decline):
        raise NotAccepted("Nothing to sign was named: a scope, a confirmation, a release or a proposal.")
    lots = (record["options"].get(scope) if scope in record["options"] else record["suite_proposal_lots"]
            if scope == "suite" else next((a["lots"] for a in record["challenger_alternatives"]
                                           if f"alternative:{a['against']}" == scope), None))
    signed = {"by": by, "at": at, "reason": reason.strip(), "page_sha256": record["page_sha256"],
              "scope": {"option": scope, "lots": lots} if scope else None,
              "holds_confirmed": confirm, "holds_released": release, "proposals_signed": hold,
              "proposals_declined": decline,
              "left_unsigned": {"scope": scope is None,
                                "holds_awaiting_confirmation": [h for h in record["holds_awaiting_confirmation"]
                                                                if h not in confirm + release],
                                "proposals_waiting": [p for p in record["proposals_waiting"] if p not in hold + decline]},
              "note": "The signature is recorded here. In the blueprint it is not carried out in the warehouse "
                      "stand-in, which lives for one session, and the person is not authenticated: the role is the "
                      "text given to the command. In a company both sit behind the warehouse system's own sign-in."}
    out = {**record, "record_of": "the page as signed", "signed": signed}
    out["record_sha256"] = hashlib.sha256(_canonical(out).encode("utf-8")).hexdigest()
    target = Path(out_path) if out_path else record_path.with_name(record_path.name.replace(".record.json", "") + ".signed.json")
    if target.exists():
        raise NotAccepted(f"{target.name} exists already. A signed record is not overwritten.")
    with target.open("w", encoding="utf-8", newline="\n") as handle:
        handle.write(json.dumps(out, indent=1, ensure_ascii=False) + "\n")
    return {**out, "written_to": str(target)}


def verify(signed_path: Path, page_path: Path) -> list[str]:
    """Is the signed record intact, and is the page file still the page that was signed? An empty list means yes."""
    record = json.loads(Path(signed_path).read_text(encoding="utf-8"))
    problems = []
    stated = record.pop("record_sha256", None)
    if stated != hashlib.sha256(_canonical(record).encode("utf-8")).hexdigest():
        problems.append("The signed record has been changed since it was written: its own hash does not match.")
    if record.get("signed") is None:
        problems.append("The record carries no signature.")
    elif record["signed"]["page_sha256"] != record["page_sha256"]:
        problems.append("The signature names another page than the record.")
    if body_hash(Path(page_path).read_text(encoding="utf-8")) != record["page_sha256"]:
        problems.append("The page file is not the page that was signed: its hash differs.")
    return problems
