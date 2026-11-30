# Business case: Complaint-to-Root-Cause Quality Agent

**Status: in build (30 November 2026).** See the [README](README.md) and the [build log](BUILD_LOG.md).

**Company:** Halden Industrial (fictional). **The value levers below are illustrative assumptions, not measured results.** Replace them with your own numbers. What is measured is how much one recall scope costs on the synthetic data, at assumed rates (see "What is measured"). Nothing here is evidence of a saving until a company measures it on its own cases.

## The problem

A customer complaint arrives. Someone must decide which lots to contain, and the decision is judged afterwards. Too narrow, and a second action follows. Too broad, and good stock is blocked, deliveries stop and trust falls. Today that decision rests on a fluent report and a signature, with no price on each choice, no statement of which traceability links are recorded and which are guessed, and no record of what the signer was shown.

## The proposal

Two agents prepare one decision for the Head of Quality Assurance: an investigator that follows the genealogy and prices three scopes by lot (narrow, middle, broad), and a challenger that argues the other scope. The company's own controls state which links are verified, inferred or missing, limit what an agent may hold, and record what the signer was shown. Everything sits alongside the quality, production, ERP and warehouse systems a company already runs. Nothing is replaced. Design status: the data, stand-ins, tools and connector are working as fixed code; the agents, the ladder lifecycle and the page are designed or in build.

## What is measured (synthetic data, rates are assumptions)

One scenario, "machine drift": a station's fastening torque left its control band two lots before the lot named in the complaint.

| Scope | Lots | Cost to contain (EUR) |
|---|---|---|
| The four lots the answer key names | 4 | 45,720 |
| The whole month at the station, the careless default | 35 | 730,848 |
| The difference | 31 | 685,128 |

Where a lot is decides what it costs. One lot already at the customer (240 units) costs EUR 22,560: sorting EUR 1,080, replacement EUR 19,680, freight EUR 1,800. One lot still in the warehouse (300 units) costs EUR 360, plus about EUR 7 a day to hold. Across all 360 synthetic lots: a lot fully at the customer costs on average EUR 33,547 (275 lots), a lot fully in the warehouse EUR 1,176 (57 lots; median EUR 432). These are synthetic quantities priced at assumed rates in `data/prices.json`. They show how the cost behaves, not what a company will save.

## Value levers (all assumptions)

| Lever | Assumption | Illustrative value |
|---|---|---|
| 1. Over-scope avoided (headline) | 1,200 complaints x 5% needing a scope decision = 60 cases. In 30% of them a priced middle option replaces the broad default = 18 cases. 3 lots fewer per case = 54 lots. Of these, 40% have already shipped, priced at EUR 33,547 each; 60% are still in the warehouse, priced at EUR 1,176 each. 54 x (0.40 x 33,547 + 0.60 x 1,176) | EUR 762,700 |
| 2. Second action avoided | 2 cases a year in which a stated genealogy gap prevents a too-narrow scope; EUR 150,000 per second containment | EUR 300,000 |
| 3. Investigation time saved | 1,200 complaints x 16 h x EUR 80/h x 40% | EUR 614,400 |

The three levers are not added up. Lever 1 depends on one assumption above all: how many of the avoided lots have already shipped when the problem is found.

| Share of avoided lots already shipped | Lever 1 (EUR) |
|---|---|
| 20% | 413,100 |
| 40% | 762,700 |
| 60% | 1,112,300 |

The earlier version of this lever used a flat EUR 9,000 per lot. At the average prices above it is equivalent to assuming that about 24% of the avoided lots have shipped, and it hid the question that matters. The faster a complaint is scoped and a hold is placed, the fewer lots have shipped and the lower the cost: that is the argument for placing the hold at once.

Lever 2: in the supplier-lot scenario the build log records that the middle option costs EUR 1,844 more than the narrow one and removes EUR 45,810 of exposure. That is the cost of the lots alone. The EUR 150,000 per second action also assumes costs that the pricing tool does not model, such as customer penalties and audits, so it stays an assumption.

Further benefits, not quantified here:

- An investigation record that shows what the signer was shown
- A customer answer based on stated evidence, with the gaps named

## Cost

- **Build effort:** 60 to 80 hours for a thin working slice (assumption: one person with an AI coding assistant; the build so far is in the build log).
- **Running cost:** measured once per scenario in the three recorded runs of 29 November 2026 (Claude Fable 5.2, medium effort, both agents): EUR 3.48, 3.20 and 4.40 per case at list prices read on 20 November 2026, an upper bound because cache reads count inside the input, with the euro rate (0.92 per USD) an assumption. One run each is not an average. Both agents ran on the top model although the investigator's card says mid, so the figure is the cost of the top model. The AI Value Ledger reads these figures from the recorded runs.

## Controls

Every agent in this solution is registered in the [AI Governance Control Tower](../01-ai-governance-control-tower/README.md), acts within written rules and is logged. The agent may place a hold on a lot in the warehouse within limits; confirming or releasing a hold, anything shipped, and anything sent to a customer or an authority wait for a named person.

## Decision asked of the board

Give quality one traceable data chain from complaint to supplier lot, and one rule, owned by the company, for what an agent may hold and who confirms it.
