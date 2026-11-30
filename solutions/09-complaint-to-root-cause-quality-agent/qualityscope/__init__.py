"""Complaint-to-Root-Cause Quality Agent: who signs the recall that an AI agent scoped?

After a customer complaint one decision matters: which lots are contained or
recalled. It fails in two directions. Too narrow, and a second action follows. Too
broad, and good stock is blocked and deliveries stop. This solution is designed to
put one honest page in front of the Head of Quality Assurance and to record what
that page showed at the moment of signing.

What exists in this package:

  the systems    stand-ins for the four systems Halden already runs, under invented
                 vendor names: Hethwick Quality Records (with its own agent stand-in,
                 Hethwick Complaint Assistant, which returns a prepared proposal),
                 Tarnwell Shopfloor, Fenmark MRP and Garrowby Warehouse.
  the tools      the genealogy walk (every link verified, inferred or missing), the
                 process-data reader, the stock and shipment readers, the scope
                 pricing tool (every euro comes from it; no probabilities) and the
                 suite-proposal reader.
  the connector  the one door between an agent and the four systems. Every call is
                 announced to the Control Tower. It offers one acting operation, a
                 hold on a lot in Halden's warehouse, behind a gate: a genealogy link
                 the tool returned for the case, a complaint the ERP ties to its lot,
                 an out-of-band process record for a lot reached through a station,
                 the rung of the autonomy ladder, and the limits per case and per day.
  the checks     pure functions that read a hand-in: euro figures only from the
                 pricing tool, link status as the tool returned it, every lot named
                 exists, no cause called confirmed without a recorded evidence item,
                 claimed holds equal to the warehouse's record.
  the ladder     one rung per action type (watch, propose, act with check, act alone),
                 the step rule of solution 03, earned on checked cases and approved
                 by the Head of Quality Assurance.
  the hold desk  what a person and the clock do to a hold: confirm, release, review,
                 sign a proposal, and the two clocks, which escalate and never release.
  the agents     the Traceability Investigator and the Scope Challenger: a language
                 model in a loop (the shared harness), steered by the company
                 briefing. In build: they run on prepared replies and have one
                 recorded run on a real model per scenario (29 November 2026).
  the session    one scenario from its file to the page; the case book.
  the page       eight sections in a fixed frame, the record of what it showed, and
                 the signing command, which a person runs.
  the runs       the record of a run on a real model, started by a person with their
                 own key.
  the red team   the attacks on the hold and the page, the agent assumed taken over.

Standard library only. All data is synthetic and belongs to the fictional company
Halden Industrial.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
STATE = ROOT / "state"      # runtime files (not committed)
REPORTS = ROOT / "reports"
SOLUTIONS = ROOT.parent

# The shared building blocks live in solution 01 and in shared/, and are used as they are.
CONTROL_TOWER = SOLUTIONS / "01-ai-governance-control-tower"
SHARED = SOLUTIONS.parent / "shared"
for folder in (CONTROL_TOWER, SHARED):
    if str(folder) not in sys.path:
        sys.path.insert(0, str(folder))

from harness import Refused, act, tool_call_request  # noqa: E402,F401  every step goes through the hook

INVESTIGATOR = "quality-traceability"   # the registry identity of the Traceability Investigator (agent: in build)
CHALLENGER = "quality-challenger"       # the registry identity of the Scope Challenger (agent: in build)
DECIDER = "Head of Quality Assurance"   # the one person who signs the scope, and confirms or releases a hold

QUALITY_NAME = "Hethwick Quality Records"        # invented vendor name: the quality system
ASSISTANT_NAME = "Hethwick Complaint Assistant"  # invented name: the quality system's own agent (a stand-in, no model)
SHOPFLOOR_NAME = "Tarnwell Shopfloor"            # invented vendor name: the shop-floor system (MES)
ERP_NAME = "Fenmark MRP"                         # invented vendor name: the ERP, as in solution 03
WAREHOUSE_NAME = "Garrowby Warehouse"            # invented vendor name: the warehouse system

VERIFIED, INFERRED, MISSING = "verified", "inferred", "missing"
STRENGTH = {VERIFIED: 2, INFERRED: 1, MISSING: 0}   # a chain of links is as strong as its weakest link


def load(name: str) -> dict:
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def designed_registry() -> dict:
    """The Control Tower's registry with this solution's two cards as DESIGNED laid over it, in memory.

    Both cards were entered in the registry (solution 01) on 28 November 2026 and a test checks that
    the two agree. The overlay stays so that a change to a card can be tried here before it is entered
    there; nothing is written."""
    from control_tower import registry
    cards = dict(registry.load())
    for card in load("designed-cards.json")["agents"]:
        cards[card["id"]] = card
    return cards
