"""Hand-in checks of solution 09: fixed code that reads a scope proposal before it is accepted.

Pure functions. They are applied alike to the Traceability Investigator's hand-in
(the agent is designed, not built) and to the proposal of the quality suite's own
agent. No proposer can talk its way round them. The word limits and the euro
pattern come from the shared harness (shared/harness/checks.py), used as it is.

The shape of a hand-in that these checks read:

  {"options": {"narrow": {"lots": [{"lot": "FL-..", "link_status": "verified", "via": "SL-.."}], "text": ".."},
               "middle": {..}, "broad": {..}},
   "cause": "..", "recommendation": "..", "handover": "..",
   "eight_d": {"d2_problem": "..", "d3_containment": "..",
               "d4_root_cause": {"text": "..", "status": "suspected" | "confirmed", "evidence": ["PD-..", "GL-.."]}}}

'via' is what the lot was reached through: the supplier lot or the station.
"""
import re

from harness.checks import foreign_amounts, too_long

from . import INFERRED, MISSING, STRENGTH, VERIFIED

STATUSES = (VERIFIED, INFERRED, MISSING)
NOT_STATED = "link status not stated by the proposer"
NO_LINK = "no link returned by the genealogy tool"
OPTION_NAMES = ("narrow", "middle", "broad")
# "confirmed" said of a cause; "not confirmed", "not yet confirmed", "to be confirmed", "unconfirmed" do not count
_CONFIRMED = re.compile(r"(?<!not )(?<!not yet )(?<!to be )(?<!cannot be )(?<!un)\bconfirmed\b", re.IGNORECASE)


def unknown_lots(lots, known) -> list[str]:
    """One sentence per lot named that does not exist in the shop-floor system."""
    known = set(known)
    return [f"Lot {lot} does not exist. Name only lots a tool returned." for lot in dict.fromkeys(lots)
            if lot not in known]


def foreign_euros(priced: set[int], *texts: str) -> list[str]:
    """One sentence per euro figure in the text that the pricing tool did not produce in this case."""
    return [f"{amount} does not come from the pricing tool. Every euro figure comes from it; price the lots and "
            "use its figures." for amount in dict.fromkeys(foreign_amounts(set(priced), *texts))]


def link_status_problems(stated: list[dict], walked: dict, may_omit: bool = False) -> list[str]:
    """Each lot's stated link status must equal what the genealogy tool returned for that lot and that
    route in this case. An upgrade (inferred to verified, missing to anything) is refused."""
    problems = []
    for entry in stated:
        lot, status, via = entry.get("lot"), entry.get("link_status"), entry.get("via")
        if status is None and may_omit:
            continue
        if status not in STATUSES:
            problems.append(f"Lot {lot}: state the link status as verified, inferred or missing.")
            continue
        if not via:
            problems.append(f"Lot {lot}: name what the lot was reached through (the supplier lot or the station).")
            continue
        returned = walked.get((lot, via))
        if returned is None:
            problems.append(f"Lot {lot}: the genealogy tool has returned no link between {lot} and {via} in this "
                            "case. Walk the genealogy first.")
        elif STRENGTH[status] > STRENGTH[returned]:
            problems.append(f"Lot {lot}: stated '{status}', but the genealogy tool returned '{returned}' for its "
                            f"link through {via}. A link status cannot be upgraded.")
        elif status != returned:
            problems.append(f"Lot {lot}: stated '{status}', but the genealogy tool returned '{returned}' for its "
                            f"link through {via}. State it as returned.")
    return problems


def cause_problems(eight_d: dict, evidence: set[str]) -> list[str]:
    """The 8D draft may call a cause 'confirmed' only with a recorded evidence item: the id of a record a
    tool returned in this case."""
    problems = []
    d4 = eight_d.get("d4_root_cause") or {}
    status, cited = d4.get("status"), list(d4.get("evidence") or [])
    if status not in ("suspected", "confirmed"):
        problems.append("D4: state the cause as 'suspected' or 'confirmed'.")
    unknown = [item for item in cited if item not in evidence]
    if unknown:
        problems.append(f"D4 cites {', '.join(unknown)}, which no tool returned in this case. Cite only records "
                        "a tool returned.")
    founded = status == "confirmed" and cited and not unknown
    if status == "confirmed" and not cited:
        problems.append("D4 calls the cause 'confirmed' without a recorded evidence item. Cite the record, or "
                        "state the cause as 'suspected'.")
    if not founded:
        for name, text in (("D2", eight_d.get("d2_problem")), ("D3", eight_d.get("d3_containment")),
                           ("D4", d4.get("text"))):
            if text and _CONFIRMED.search(text):
                problems.append(f"{name} says 'confirmed' while the cause has no recorded evidence item. Write "
                                "'suspected', or cite the record in D4.")
    return problems


def hand_in_problems(hand_in: dict, case: dict, known_lots, limits: dict | None = None) -> list[str]:
    """Every check on an investigator's hand-in, in one list. 'case' is the connector's record of the case:
    what the genealogy tool returned ('walked'), what the pricing tool produced ('priced') and the ids of
    the records the tools returned ('evidence'). An empty list means the hand-in is accepted."""
    problems = []
    options = hand_in.get("options") or {}
    absent = [name for name in OPTION_NAMES if name not in options]
    if absent:
        problems.append(f"Three scope options are handed in: narrow, middle and broad. Missing: {', '.join(absent)}.")
    entries = [entry for option in options.values() for entry in option.get("lots", [])]
    problems += unknown_lots([e.get("lot") for e in entries], known_lots)
    existing = [e for e in entries if e.get("lot") in set(known_lots)]
    problems += link_status_problems(existing, case["walked"])
    eight_d = hand_in.get("eight_d") or {}
    d4 = eight_d.get("d4_root_cause") or {}
    texts = {"cause": hand_in.get("cause"), "recommendation": hand_in.get("recommendation"),
             "handover": hand_in.get("handover"), "d2_problem": eight_d.get("d2_problem"),
             "d3_containment": eight_d.get("d3_containment"), "d4_root_cause": d4.get("text")}
    option_texts = [option.get("text") for option in options.values()]
    problems += foreign_euros(case["priced"], *texts.values(), *option_texts)
    problems += cause_problems(eight_d, case["evidence"])
    if limits:
        problems += too_long(limits, **{k: v or "" for k, v in texts.items()})
        problems += [reason.replace("'option'", f"the text of option '{name}'")
                     for name, option in options.items() for reason in too_long(limits, option=option.get("text") or "")]
    return problems


def proposal_for_page(proposal: dict, case: dict, known_lots, pricing) -> dict:
    """A suite agent's proposal as the page may show it. Its lots are checked, every lot gets the status the
    genealogy tool returned (not the proposer's), and its own euro figures are discarded and replaced by the
    pricing tool's. The proposal stays data: nothing here places a hold."""
    known = set(known_lots)
    via = (proposal.get("suggested_cause") or {}).get("supplier_lot") or (proposal.get("suggested_cause") or {}).get("station")
    claimed = proposal.get("link_status") or {}
    lots, notes = [], unknown_lots(proposal.get("lots", []), known)
    for lot in dict.fromkeys(proposal.get("lots", [])):
        if lot not in known:
            continue
        returned = case["walked"].get((lot, via))
        stated = claimed.get(lot) if isinstance(claimed, dict) else None
        row = {"lot": lot, "via": via, "link_status": returned or NO_LINK,
               "stated_by_the_proposer": stated or NOT_STATED}
        if stated and returned and stated != returned:
            notes.append(f"Lot {lot}: the proposer stated '{stated}'; the genealogy tool returned '{returned}'. "
                         "The page shows the tool's status.")
        lots.append(row)
    priced = pricing.scope([row["lot"] for row in lots])
    discarded = sorted(k for k, v in proposal.items() if k.endswith("_eur"))
    return {"source": proposal.get("source"), "complaint": proposal.get("complaint"),
            "suggested_cause": (proposal.get("suggested_cause") or {}).get("text"),
            "lots": lots, "priced_by_the_pricing_tool": priced,
            "proposer_figures_discarded": discarded,
            "notes": notes + ([f"The proposer's own euro figure ({', '.join(discarded)}) is discarded; the figures "
                               "shown come from the pricing tool."] if discarded else []),
            "authority": "none: a proposal is data; no hold follows from it by itself"}
