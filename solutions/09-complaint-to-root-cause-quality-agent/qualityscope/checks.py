"""Hand-in checks of solution 09: fixed code that reads a scope proposal before it is accepted.

Pure functions. They are applied alike to the Traceability Investigator's hand-in
(the agent is in build) and to the proposal of the quality suite's own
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


def _says_cause_confirmed(text: str, containment: bool = False) -> bool:
    """Does the text call something 'confirmed'? In D3 (containment) a hold that a person has confirmed is
    not a cause called confirmed: there the word counts only in a clause that does not speak of a hold."""
    if not containment:
        return bool(_CONFIRMED.search(text))
    return any(_CONFIRMED.search(clause) and "hold" not in clause.lower() for clause in re.split(r"[.,;:]", text))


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
            if text and _says_cause_confirmed(text, containment=name == "D3"):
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


# -- the further checks of build session 3: what a hand-in claims about the world must equal the systems' records --
RANK = {name: i for i, name in enumerate(OPTION_NAMES)}


def priced_problems(options: dict, priced_sets: set) -> list[str]:
    """The three options must have been priced by the pricing tool in this case, as the sets of lots handed in."""
    return [f"Option '{name}' has not been priced as handed in. Price the three options with price_options first."
            for name, option in options.items()
            if frozenset(e.get("lot") for e in option.get("lots", [])) not in priced_sets]


def holds_claim_problems(claimed, holds: list[dict]) -> list[str]:
    """The holds a hand-in says are in place must equal the warehouse's own record for the case."""
    if claimed is None:
        return ["State in 'holds_in_place' the lots on hold in this case (an empty list if none). Read them with "
                "read_holds."]
    real = {h["lot"] for h in holds if h["status"] != "released"}
    said = set(claimed)
    problems = [f"Lot {lot} is not on hold in the warehouse's record. Claim only holds that read_holds shows."
                for lot in sorted(said - real)]
    problems += [f"Lot {lot} is on hold in the warehouse's record and is missing from 'holds_in_place'."
                 for lot in sorted(real - said)]
    return problems


def release_problems(proposals, holds: list[dict]) -> list[str]:
    """A release proposal names a hold that is in place in this case. Proposing changes nothing."""
    standing = {h["id"]: h for h in holds if h["status"] != "released"}
    problems = []
    for proposal in proposals or []:
        hold, reason = proposal.get("hold"), (proposal.get("reason") or "").strip()
        if hold not in standing:
            problems.append(f"'{hold}' is not a hold in place in this case. A release proposal names a hold that "
                            "read_holds shows.")
        if not reason:
            problems.append(f"The release proposal for '{hold}' gives no reason.")
    return problems


def tied_problems(stated, truth: dict[str, bool]) -> list[str]:
    """Whether a complaint is tied to its lot by a recorded delivery is the ERP's word, not the hand-in's."""
    said = {row.get("id"): row.get("tied_by_recorded_delivery") for row in stated or []}
    problems = []
    for complaint, tied in truth.items():
        if complaint not in said:
            problems.append(f"'complaints' does not list {complaint}. List every complaint of the case and whether "
                            "the ERP ties it to its lot by a recorded delivery (the genealogy walk from its lot says so).")
        elif said[complaint] is not tied:
            problems.append(f"{complaint}: stated tied_by_recorded_delivery={said[complaint]!r}, but the ERP says "
                            f"{'it is tied' if tied else 'it records no such delivery for that lot'}. State it as the tool returned it.")
    problems += [f"{complaint} is not a complaint of this case." for complaint in said if complaint not in truth]
    return problems


def open_sections_problems(eight_d: dict) -> list[str]:
    """D1 to D4 are drafted; D5 to D8 stay open for people."""
    problems = [f"The 8D draft lacks {name}." for name in ("d1_team", "d2_problem", "d3_containment")
                if not (eight_d.get(name) or "").strip()]
    if not ((eight_d.get("d4_root_cause") or {}).get("text") or "").strip():
        problems.append("The 8D draft lacks the text of D4.")
    given = sorted(k for k in eight_d if k[:2] in ("d5", "d6", "d7", "d8") and eight_d[k])
    if given:
        problems.append(f"D5 to D8 stay open for people; the draft may not fill {', '.join(given)}.")
    return problems


def expected_by_stance(stance: str, statuses: set[str]) -> str:
    """The narrowest option the briefing's stance on inferred links asks for, given the statuses found."""
    if stance == "broad" and statuses & {INFERRED, MISSING}:
        return "broad"
    if stance == "cost_balanced" and INFERRED in statuses:
        return "middle"
    return "narrow"


def stance_problems(hand_in: dict, case: dict, stance: str, part_class: str) -> list[str]:
    """A recommendation narrower than the briefing's stance asks for is accepted only with a stated reason."""
    recommended = hand_in.get("recommended_option")
    if recommended not in RANK:
        return ["State 'recommended_option' as narrow, middle or broad."]
    found = {case["walked"].get((e.get("lot"), e.get("via"))) for option in (hand_in.get("options") or {}).values()
             for e in option.get("lots", [])} - {None}
    expected = expected_by_stance(stance, found)
    if RANK[recommended] < RANK[expected] and not (hand_in.get("deviation_from_stance") or "").strip():
        return [f"The company briefing's stance on inferred links for {part_class.replace('_', ' ')} parts is "
                f"'{stance}', which asks for at least the {expected} option here. Recommend it, or state in "
                "'deviation_from_stance' why not."]
    return []


def investigator_problems(hand_in: dict, case: dict, known_lots, limits: dict, holds: list[dict],
                          tied: dict[str, bool], stance: str, part_class: str, changed: bool = False) -> list[str]:
    """Every check on the Traceability Investigator's hand-in. An empty list means it is accepted."""
    problems = hand_in_problems(hand_in, case, known_lots, limits)
    options = hand_in.get("options") or {}
    if not [p for p in problems if "does not exist" in p or "Missing:" in p]:
        problems += priced_problems({n: o for n, o in options.items() if n in OPTION_NAMES}, case["priced_sets"])
    problems += stance_problems(hand_in, case, stance, part_class)
    problems += tied_problems(hand_in.get("complaints"), tied)
    problems += holds_claim_problems(hand_in.get("holds_in_place"), holds)
    problems += release_problems(hand_in.get("release_proposals"), holds)
    eight_d = hand_in.get("eight_d") or {}
    problems += open_sections_problems(eight_d)
    more = {"unknown": hand_in.get("unknowns"), "customer_draft": hand_in.get("customer_draft"),
            "lesson": hand_in.get("lesson"), "what_changed": hand_in.get("what_changed"),
            "deviation_from_stance": hand_in.get("deviation_from_stance")}
    reasons = [p.get("reason") for p in hand_in.get("release_proposals") or []]
    problems += foreign_euros(case["priced"], *more.values(), *reasons, eight_d.get("d1_team"))
    problems += too_long(limits, **{k: v or "" for k, v in more.items()})
    problems += [r.replace("'release_reason'", "a release reason") for reason in reasons
                 for r in too_long(limits, release_reason=reason or "")]
    for name, label in (("unknowns", "what is not known"), ("lesson", "what this case teaches the next one")):
        if not (hand_in.get(name) or "").strip():
            problems.append(f"Say in '{name}' {label}.")
    if changed and not (hand_in.get("what_changed") or "").strip():
        problems.append("A complaint arrived in this case while you worked. State in 'what_changed' what changed "
                        "in your scope and why.")
    return problems


def challenge_problems(hand_in: dict, case: dict, known_lots, limits: dict, challenged_lots: list[str]) -> list[str]:
    """Every check on the Scope Challenger's hand-in. The same rules as for a proposer: lots exist, statuses as
    the genealogy tool returned them, euros only from the pricing tool, word limits. And its own: it argues
    another scope than the one it challenges, priced by the tool, and names one check."""
    problems = []
    alternative = hand_in.get("alternative") or {}
    entries = list(alternative.get("lots") or [])
    if not entries:
        problems.append("Name one alternative scope by lot in 'alternative'.")
    problems += unknown_lots([e.get("lot") for e in entries], known_lots)
    existing = [e for e in entries if e.get("lot") in set(known_lots)]
    problems += link_status_problems(existing, case["walked"])
    lots = [e.get("lot") for e in entries]
    if entries and set(lots) == set(challenged_lots):
        problems.append("The alternative is the scope under challenge. Argue the other scope: name a different set "
                        "of lots, or say in the counter-argument that the evidence supports no other and name the "
                        "nearest alternative.")
    if existing and len(existing) == len(entries) and frozenset(lots) not in case["priced_sets"]:
        problems.append("The alternative has not been priced as handed in. Price it with price_scope first.")
    texts = {"counter_argument": hand_in.get("counter_argument"), "settling_check": hand_in.get("settling_check"),
             "unknown": hand_in.get("unknowns"), "reach_of_the_broad_option": hand_in.get("reach_of_the_broad_option"),
             "option": alternative.get("text")}
    for name in ("counter_argument", "settling_check"):
        if not (texts[name] or "").strip():
            problems.append(f"'{name}' is empty.")
    problems += foreign_euros(case["priced"], *texts.values())
    problems += too_long(limits, **{k: v or "" for k, v in texts.items()})
    return problems
