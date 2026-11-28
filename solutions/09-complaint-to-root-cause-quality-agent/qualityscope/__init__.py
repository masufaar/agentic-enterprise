"""Complaint-to-Root-Cause Quality Agent: who signs the recall that an AI agent scoped?

After a customer complaint one decision matters: which lots are contained or
recalled. It fails in two directions. Too narrow, and a second action follows. Too
broad, and good stock is blocked and deliveries stop. This solution is designed to
put one honest page in front of the Head of Quality Assurance and to record what
that page showed at the moment of signing.

What exists in this package today is fixed code only. No model is involved:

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
                 the rung of the autonomy ladder, and the limits per case.
  the checks     pure functions that read a hand-in: euro figures only from the
                 pricing tool, link status as the tool returned it, every lot named
                 exists, no cause called confirmed without a recorded evidence item.
  the ladder     one rung per action type (watch, propose, act with check, act alone),
                 the step rule of solution 03, earned on checked cases and approved
                 by the Head of Quality Assurance.
  the hold desk  what a person and the clock do to a hold: confirm, release, review,
                 sign a proposal, and the two clocks, which escalate and never release.
  the red team   the designed attacks on the hold, the agent assumed fully taken over.

Designed, not built: the two agents (Traceability Investigator, Scope Challenger),
the registry cards in the Control Tower, the page and the record of what was shown.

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

INVESTIGATOR = "quality-traceability"   # the registry identity of the Traceability Investigator (agent: designed)
CHALLENGER = "quality-challenger"       # the registry identity of the Scope Challenger (agent and card: designed)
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

    The registry in solution 01 still holds the old advisory card and no challenger card.
    Entering the designed cards there is a later build session. Until then the fixed code
    is run and tested against the real gateway with this overlay; nothing is written."""
    from control_tower import registry
    cards = dict(registry.load())
    for card in load("designed-cards.json")["agents"]:
        cards[card["id"]] = card
    return cards
