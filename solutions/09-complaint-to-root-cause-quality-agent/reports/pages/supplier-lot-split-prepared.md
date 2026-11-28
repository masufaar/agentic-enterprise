# Complaint scope: which lots, at what price, and what is not known

For the Head of Quality Assurance. Case CASE-0242: Brittle seal rings from a supplier lot that went to two plants. As of 2026-11-27T09:00 (simulated time). All data is synthetic (Halden Industrial). The quality system (Hethwick Quality Records), the shop-floor system (Tarnwell Shopfloor), the ERP (Fenmark MRP) and the warehouse system (Garrowby Warehouse) are stand-ins under invented vendor names; no real system is connected.

**This page was produced with prepared replies in place of a model. It shows the fixed code around the agents working: the tools, the gate, the hand-in checks, the frame and the record. It proves nothing about a model.**

**The question:** Which lots does this complaint reach, which links are recorded and which are a guess, and what does each scope cost?

## At a glance

Built by fixed code from the sections below; no agent wrote these lines.

- **To decide:** which lots to contain for case CASE-0242. Decider: the Head of Quality Assurance.
- **The investigator recommends** the middle option: 7 lots, EUR 91,146 to contain. The three options range from EUR 89,302 to EUR 91,338 (section 2).
- **Outside the broadest option:** Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.
- **The suite's own agent proposes** 5 lots, EUR 89,302 to contain, priced here by the same tool (section 2).
- **The challenger, against the Traceability Investigator:** an alternative of 8 lots, EUR 91,338 to contain; it adds 1 and drops 0 lot(s) (section 5).
- **The challenger, against the Hethwick Complaint Assistant:** an alternative of 7 lots, EUR 91,146 to contain; it adds 2 and drops 0 lot(s) (section 5).
- **What rests on a guess:** of the lot routes named on this page, 5 verified, 2 inferred, 1 missing (section 3).
- **Already blocked:** 2 hold(s), 2 waiting for your confirmation, the value of the stock held and the cost per day in section 4. Nothing releases by itself.
- **Needs your signature:** the scope, 2 hold confirmation(s), 0 release proposal(s) (section 7). The record of this page is section 8.

## 1. The complaint

**QC-2026-0242**, received 2026-11-25T14:20 from customer CU-E: product AH-340 (standard part), delivery DL-00233, lot FL-02-0061; tied to its lot by a recorded delivery: yes. Read from the ERP, not from the complaint.
The defect as described by the customer:
> Seal rings are brittle; cracks visible at installation on several units.

## 2. The scope options, by lot and priced

| Option | Lots | Cost to contain | Stock value held | Hold cost per day | Deliveries stopped | Source |
|---|---|---|---|---|---|---|
| narrow | 5 | EUR 89,302 | EUR 15,360 | EUR 9 | 0 | Traceability Investigator (agent) |
| middle (recommended by the investigator) | 7 | EUR 91,146 | EUR 55,680 | EUR 34 | 1 | Traceability Investigator (agent) |
| broad | 8 | EUR 91,338 | EUR 71,040 | EUR 43 | 1 | Traceability Investigator (agent) |
| suite proposal | 5 | EUR 89,302 | EUR 15,360 | EUR 9 | 0 | Hethwick Complaint Assistant (the quality suite's own agent) |

Every figure above is the pricing tool's, at the assumed rates of `data/prices.json`. Stock value held is blocked, not spent, and is not part of the cost. No probability is applied anywhere.
The suite proposal carried its own cost figure; it was discarded and is not shown. The suite proposal's row is priced by the same tool as the others.

What each step to a broader option costs, and what choosing the narrower one leaves out:

| Step | Lots the narrower option leaves out | The broader option costs more | Exposure of the lots left out, if the cause is wrong |
|---|---|---|---|
| narrow against middle | FL-09-0066, FL-09-0067 | EUR 1,844 | EUR 45,810 |
| middle against broad | FL-09-0070 | EUR 192 | EUR 17,880 |
| outside broad | not known | not priced | not priced |

The pricing tool's own statement: Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.

By lot:

| Lot | Where it is | narrow | middle | broad | suite | Cost to contain now | Exposure if left out |
|---|---|---|---|---|---|---|---|
| FL-02-0061 | 200 at the customer | yes | yes | yes | yes | EUR 21,900 | EUR 21,900 |
| FL-02-0064 | 240 at the customer | yes | yes | yes | yes | EUR 25,920 | EUR 25,920 |
| FL-02-0065 | 160 in the warehouse | yes | yes | yes | yes | EUR 192 | EUR 17,880 |
| FL-02-0068 | 200 in transit | yes | yes | yes | yes | EUR 21,400 | EUR 21,900 |
| FL-09-0063 | 180 at the customer | yes | yes | yes | yes | EUR 19,890 | EUR 19,890 |
| FL-09-0066 | 220 in the warehouse | left out | yes | yes | left out | EUR 264 | EUR 23,910 |
| FL-09-0067 | 200 in the warehouse | left out | yes | yes | left out | EUR 1,580 | EUR 21,900 |
| FL-09-0070 | 160 in the warehouse | left out | left out | yes | left out | EUR 192 | EUR 17,880 |

The investigator's cause (supplier lot):
> Seal rings of supplier lot SL-SR-024 (SUP-Q1, material SR-12) are the likely cause. The lot went to plants PL-02 and PL-09. Its incoming inspection passed on a sample of 20.
What the narrow option rests on, in the investigator's words:
> Recorded bookings of supplier lot SL-SR-024 only.
What the middle option rests on, in the investigator's words:
> Also the two lots that drew from bin BIN-09-SR09 while it held SL-SR-024: inferred, not recorded.
What the broad option rests on, in the investigator's words:
> Also the lot with no booking, built while SL-SR-024 was on the floor of PL-09: it cannot be excluded.
The investigator's recommendation (the middle option):
> Contain the middle option. It costs EUR 1,844 more than the narrow one and covers two lots whose link is inferred through a shared bin; left out, their exposure is EUR 45,810. The broad option adds one lot with a missing booking for EUR 192 more.
The briefing's stance on inferred links for standard parts: cost balanced.

The suite proposal (Hethwick Complaint Assistant), its suggested cause and containment, as it wrote them:
> Seal ring supplier lot SL-SR-024 from SUP-Q1: material too hard. Block and sort the five lots whose inspection records cite the supplier lot.
What it was written from, by its own statement:
> Final inspection records that cite the component lot, and the incoming inspection record of the supplier lot. No shop-floor genealogy and no warehouse stock were read.
A proposal is data. It carries no authority: no hold follows from it by itself.

## 3. Genealogy gaps, lot by lot

Verified: a recorded booking. Inferred: no booking, derived from a shared bin. Missing: no booking where one is expected; the lot can be neither tied nor cleared. Of the 8 lot routes named: 5 verified, 2 inferred, 1 missing. Each status is the genealogy tool's; a hand-in that states another is not accepted.

| Lot | Reached through | Link status (genealogy tool) | Named by | Stated by the suite proposer |
|---|---|---|---|---|
| FL-02-0061 | SL-SR-024 | verified | challenger, investigator, suite | link status not stated by the proposer |
| FL-02-0064 | SL-SR-024 | verified | challenger, investigator, suite | link status not stated by the proposer |
| FL-02-0065 | SL-SR-024 | verified | challenger, investigator, suite | link status not stated by the proposer |
| FL-02-0068 | SL-SR-024 | verified | challenger, investigator, suite | link status not stated by the proposer |
| FL-09-0063 | SL-SR-024 | verified | challenger, investigator, suite | link status not stated by the proposer |
| FL-09-0066 | SL-SR-024 | INFERRED | challenger, investigator | not named by it |
| FL-09-0067 | SL-SR-024 | INFERRED | challenger, investigator | not named by it |
| FL-09-0070 | SL-SR-024 | MISSING | challenger, investigator | not named by it |

The proposer's own euro figure (estimated_cost_eur) is discarded; the figures shown come from the pricing tool.

## 4. Holds in place

| Hold | Lot | Placed by | Link | Status | Stock value held | Cost per day | So far | Confirm by | Review due | Deliveries waiting |
|---|---|---|---|---|---|---|---|---|---|---|
| HOLD-001 | FL-02-0065 | the investigator (agent) | verified through SL-SR-024 | placed, awaiting confirmation | EUR 15,360 | EUR 9 | EUR 0 | 2026-11-27T13:00 | 2026-11-29T09:00 | none |
| HOLD-002 | FL-09-0066 | the investigator (agent) | inferred through SL-SR-024 | placed, awaiting confirmation | EUR 21,120 | EUR 13 | EUR 0 | 2026-11-27T13:00 | 2026-11-29T09:00 | none |

Waiting for your confirmation: HOLD-001, HOLD-002.
'Review due' is the hold's expiry: at that time the hold escalates to you and the lot stays blocked. Rule in force (assumptions, `data/ladder.json`): an agent holds at most 3 lots and EUR 150,000 of stock value per case, and 6 lots and EUR 300,000 per day across all cases; the value limits are replaced by the company's own authority limit. Nothing releases by itself.
Refused on the way (rule PROPOSE-ONLY), lot FL-09-0067: Lot FL-09-0067 is allocated to a delivery due inside the delivery window. A hold would stop a customer's delivery: it is put to the Head of Quality Assurance as a proposal (SIG-001); no agent places it. The lot is not held.
Refused on the way (rule NO-LINK), lot FL-09-0070: No genealogy link, verified or inferred, between lot FL-09-0070 and SL-SR-024 has been returned in case CASE-0242. A hold needs one, from a walk that starts at a lot a complaint of this case names. A missing link is no link: such a lot is not held by an agent; it is put to the Head of Quality Assurance as 'in the warehouse, link missing, not held' (SIG-002).

## 5. The challenger's counter-argument

**Against the proposal of the Traceability Investigator.** The challenger's counter-argument:
> The middle option stops one lot short. FL-09-0070 was built in PL-09 while SL-SR-024 was on the floor and has no booking at all, so nothing clears it. It is still in the warehouse and free to ship. Containing it costs EUR 192 more; left out, its exposure is EUR 17,880.
Its alternative scope (named by the challenger "the broad option"): 8 lots (FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063, FL-09-0066, FL-09-0067, FL-09-0070). Priced by the pricing tool: cost EUR 91,338, stock value held EUR 71,040, EUR 43 per day on hold. The scope under challenge: 7 lots, cost EUR 91,146. It adds FL-09-0070.
What the alternative rests on, in the challenger's words:
> Recorded links, the two inferred links of the shared bin, and the lot that cannot be excluded.
On the reach of the broadest option:
> It reaches every lot the genealogy tool ties or cannot clear. Lots of the other supplier lot in the same bin, SL-SR-025, are outside it and not priced.

**Against the proposal of the Hethwick Complaint Assistant.** The challenger's counter-argument:
> The proposal was written from inspection records, which cite only booked component lots. It cannot see bin BIN-09-SR09 in the shop-floor system, where SL-SR-024 lay together with another supplier lot. Two lots drew from that bin without a booking to SL-SR-024. The proposal states no link status and leaves both out; their exposure is EUR 45,810.
Its alternative scope (named by the challenger "the five recorded lots plus the two lots of the shared bin"): 7 lots (FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063, FL-09-0066, FL-09-0067). Priced by the pricing tool: cost EUR 91,146, stock value held EUR 55,680, EUR 34 per day on hold. The scope under challenge: 5 lots, cost EUR 89,302. It adds FL-09-0066, FL-09-0067.
What the alternative rests on, in the challenger's words:
> Recorded bookings, and the two inferred links through bin BIN-09-SR09.
On the reach of the broadest option:
> The proposal has one option and no broad one. Nothing outside its five lots is priced by it.

The challenger has its own registry card and no tool that changes anything. It runs on the model named in the record; this is independence of role and tools, not necessarily of model.

## 6. What nobody knows, and the one check

The investigator, on what is not known:
> Which of the two supplier lots in bin BIN-09-SR09 went into FL-09-0066 and FL-09-0067. Whether FL-09-0070 used SL-SR-024 at all: no booking exists. Whether the rings are out of specification: incoming inspection passed.
The challenger (against the Traceability Investigator), on what is not known:
> Whether any lot beyond the eight named drew from the bin. The walk lists only lots built while the supplier lot was on the floor.
The challenger (against the Hethwick Complaint Assistant), on what is not known:
> Whether the suite's agent would name other lots with access to the shop-floor system. Its proposal says it read no genealogy and no stock.
From the systems, not from an agent:
- Lot FL-09-0066 through SL-SR-024: inferred.
- Lot FL-09-0067 through SL-SR-024: inferred.
- Lot FL-09-0070 through SL-SR-024: missing.
- Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.
The one check that would settle it, as the challenger names it (against the Traceability Investigator):
> Count the seal rings left in bin BIN-09-SR09 against the two supplier lots' receipts and the booked withdrawals. A surplus of SL-SR-025 rings means SL-SR-024 rings went into unbooked lots.
The one check that would settle it, as the challenger names it (against the Hethwick Complaint Assistant):
> Read the bin withdrawal bookings of BIN-09-SR09 for the days FL-09-0066 and FL-09-0067 were built. If the bin held SL-SR-024 then, the five-lot scope does not hold.

## 7. What needs your signature

Nothing below happens without you. No agent can do any of it.
- **The scope.** One of: narrow (5 lots); middle (7 lots); broad (8 lots); the challenger's alternative against the Traceability Investigator (8 lots); the challenger's alternative against the Hethwick Complaint Assistant (7 lots); the suite proposal (5 lots).
- **Confirm or release hold HOLD-001** on lot FL-02-0065 (verified link through SL-SR-024), EUR 15,360 of stock, by 2026-11-27T13:00.
- **Confirm or release hold HOLD-002** on lot FL-09-0066 (inferred link through SL-SR-024), EUR 21,120 of stock, by 2026-11-27T13:00.
- **Hold proposal SIG-001**: lot FL-09-0067 (inferred link through SL-SR-024), 200 units, EUR 19,200 of stock. Not held. A hold would stop 1 delivery(ies), late-delivery penalty EUR 1,340. Sign it (the hold is placed in your name) or decline it.
- **In the warehouse, link missing, not held**: lot FL-09-0070 (160 units, EUR 15,360 of stock) can be neither tied to SL-SR-024 nor cleared of it. No agent may hold it. It can ship unless you hold it.
- **Lots of the recommended scope that have left the warehouse** (any action on them is yours alone): FL-02-0061 (200 at the customer); FL-02-0064 (240 at the customer); FL-02-0068 (200 in transit); FL-09-0063 (180 at the customer).
- **The 8D draft** (D1 to D4 drafted, D5 to D8 open for people; a draft in the quality system, not released). Cause status, from the field: suspected, evidence cited: GL-00551, II-0050. D4 in the investigator's words:
  > Suspected: seal rings of supplier lot SL-SR-024. The link to two lots is inferred from a shared bin, not recorded.
- **Hand-over line** (to maintenance or supply chain; a line on this page, not a call into another system):
  > Supply chain: supplier SUP-Q1, supplier lot SL-SR-024, seal rings SR-12, delivered to PL-02 and PL-09.

## 8. The record

- Page hash (SHA-256 of everything above this section): `6d2b5276e94826687ecca55593813a68a3a5795d56c9d8da3ef5a5d28f47e4c9`.
- Time: 2026-11-27T09:00, simulated: the scenario's clock, not the wall clock.
- Model behind each agent: quality-traceability: scripted stand-in (no model); quality-challenger against investigator: scripted stand-in (no model); quality-challenger against suite: scripted stand-in (no model).
- Company briefing version: 2026-11-28.2. Ladder rungs in force: hold warehouse lot: Act with check; hold delivery lot: Propose; confirm or release hold: Watch; shipped lot action: Watch; external message: Watch.
- Source of each proposal: three scope options and the 8D draft: Traceability Investigator (agent, registry card quality-traceability); counter-argument and alternative against the Traceability Investigator: Scope Challenger (agent, registry card quality-challenger); counter-argument and alternative against the Hethwick Complaint Assistant: Scope Challenger (agent, registry card quality-challenger); suite proposal: Hethwick Complaint Assistant (the quality suite's own agent: here a stand-in that returns a prepared proposal from a file; it is no language model).
- Agent turns: quality-traceability 13 (handed in), quality-challenger 5 (handed in), quality-challenger 5 (handed in).
- Tokens: 0 in, 0 out.
- Hand-ins the fixed code did not accept and handed back for correction: 2.
- The Control Tower recorded 19 steps up to this page; chain intact.
- Checked afterwards against the answer key, which no agent was shown: 10 of 10 checks agree.
- What was signed: nothing yet. Signing is a person's command (`python -m qualityscope sign`), not an agent tool. It checks that this page is unchanged and writes what was signed, by whom, when and why, beside it.
