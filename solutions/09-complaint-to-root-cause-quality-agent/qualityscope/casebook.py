"""The case book of solution 09: what one complaint taught, kept for the next one.

The shared harness's case book (shared/harness/cases.py), one file per case, with
this solution's own question: which earlier cases share something with a new
complaint (the product, the defect class, the traced material, a station or a
supplier lot).

Who writes what:
  - the facts of a case are written by fixed code (the session), never by an agent:
    what was recommended, which link statuses the genealogy tool returned, which
    holds stand, and what still waits for a signature;
  - the lesson is the investigator's own sentence, kept as a quotation. It is not a
    rule. A rule changes only when a person edits the company briefing;
  - 'check_first' is worked out by fixed code from the facts (for example: an
    inferred link through a shared bin was found), so the next case is told what
    to look at first even if the agent's sentence says nothing.

Reading goes through the Control Tower under the reading agent's own identity
(cases.read, on both cards). No agent card of this solution holds a tool for
writing a case, so no agent can write its own memory: the session's fixed code
writes it, and the write is recorded in the Control Tower's audit trail under the
source 'case-book'.
"""
import json

import harness.cases
from harness import act

from . import INFERRED, MISSING

SHOWN = ("case", "status", "complaints", "product", "defect_class", "material", "cause_kind", "cause_via",
         "recommended_option", "link_statuses", "check_first", "challenger_alternative_differs", "lesson")


class CaseBook(harness.cases.CaseBook):
    writer = "case-book (fixed code)"

    def write(self, gateway, case: dict) -> dict:
        gateway.audit.append({"source": "case-book", "mode": "execute", "agent_id": None, "tool": "cases.write",
                              "params": {"case": case["case"], "status": case["status"]}, "decision": "executed",
                              "rule": None, "reason": "The case was written by fixed code after the page was built.",
                              "approved_by": None})
        self.folder.mkdir(parents=True, exist_ok=True)
        with (self.folder / f"{case['case']}.json").open("w", encoding="utf-8", newline="\n") as handle:
            handle.write(json.dumps(case, indent=1, ensure_ascii=False) + "\n")
        return case

    def matching(self, facts: dict) -> list[dict]:
        """Earlier cases that share something with this complaint, newest first, and what they share."""
        found = []
        for case in self.all():
            if case["case"] == facts.get("case"):
                continue
            shared = [words for same, words in (
                (case.get("product") == facts.get("product"), "the same product"),
                (case.get("defect_class") == facts.get("defect_class"), "the same defect class"),
                (bool(facts.get("material")) and case.get("material") == facts.get("material"),
                 "the same traced material"),
                (bool(case.get("cause_via")) and case.get("cause_via") in (facts.get("stations") or []),
                 "a station of the complained lot"),
                (bool(case.get("cause_via")) and case.get("cause_via") in (facts.get("supplier_lots") or []),
                 "the supplier lot of the complained lot")) if same]
            if shared:
                found.append({**{k: case.get(k) for k in SHOWN}, "shares_with_this_complaint": shared})
        return sorted(found, key=lambda c: c["case"], reverse=True)[:8]

    def read(self, gateway, agent_id: str, facts: dict) -> dict:
        act(gateway, agent_id, "cases.read", {"what": "earlier cases", "case": facts.get("case")})
        found = self.matching(facts)
        if not found:
            return {"earlier_cases": [], "note": "No earlier case shares a product, a defect class, a material, a "
                                                 "station or a supplier lot with this complaint."}
        return {"earlier_cases": found,
                "note": "Facts are written by fixed code. Each lesson is one agent's sentence about one case: it is "
                        "not a rule. 'check_first' says what an earlier case found that is worth looking at first."}


def check_first(statuses: dict[str, int], cause_kind: str, changed: bool) -> list[str]:
    """What the next case should look at first, worked out by fixed code from this case's facts."""
    hints = []
    if statuses.get(INFERRED):
        hints.append("Bin links: this case had lots that drew from a bin shared by two supplier lots (inferred "
                     "links). Check the bins of the supplier lot before settling on the recorded bookings.")
    if statuses.get(MISSING):
        hints.append("Missing bookings: this case had a lot with no booking, built while the supplier lot was on "
                     "the floor. Such a lot can be neither tied nor cleared; no agent may hold it.")
    if changed:
        hints.append("A second complaint changed the first hypothesis in this case. Check what the complained lots "
                     "share upstream before settling on a machine window.")
    if cause_kind == "machine":
        hints.append("Process data: the excursion was inside the specification and passed inspection; only the "
                     "control band showed it.")
    return hints
