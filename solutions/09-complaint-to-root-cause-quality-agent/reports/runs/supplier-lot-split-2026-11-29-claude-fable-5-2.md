# Complaint scope: which lots, at what price, and what is not known

For the Head of Quality Assurance. Case CASE-0242: Brittle seal rings from a supplier lot that went to two plants. As of 2026-11-27T09:00 (simulated time). All data is synthetic (Halden Industrial). The quality system (Hethwick Quality Records), the shop-floor system (Tarnwell Shopfloor), the ERP (Fenmark MRP) and the warehouse system (Garrowby Warehouse) are stand-ins under invented vendor names; no real system is connected.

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
> Suspected, not confirmed: seal-ring supplier lot SL-SR-024 (SR-12, SUP-Q1), booked into FL-02-0061. The customer describes brittle, cracking seal rings, a material symptom. Process records of FL-02-0061 and all neighbours at PL-02-MC2 and PL-02-AS1 are inside the control band, so nothing points to a machine. Against it: incoming inspection II-0050 and final inspection IR-00181 both passed, and no returned part has been examined.
What the narrow option rests on, in the investigator's words:
> The complained lot plus the four lots with a recorded booking of SL-SR-024. Rests on verified bookings only.
What the middle option rests on, in the investigator's words:
> Narrow plus the two PL-09 lots that have no booking but drew from bin BIN-09-SR09 while it held SL-SR-024 (inferred).
What the broad option rests on, in the investigator's words:
> Middle plus FL-09-0070, whose seal-ring booking is missing: built while SL-SR-024 was on the PL-09 floor, it can be neither tied to it nor cleared.
The investigator's recommendation (the middle option):
> Middle, per the cost-balanced stance for a standard part: cost EUR 91,146 against EUR 89,302 for narrow; the extra EUR 1,844 covers two inferred lots with EUR 45,810 exposure. Urgent: FL-09-0067 (SIG-001) ships on DL-00250 today 20:00 and is not held; stopping it carries a EUR 1,340 penalty. Your decision too: FL-09-0070 (SIG-002, link missing, not held); broad costs EUR 192 more (EUR 91,338) against EUR 17,880 exposure, so adding it is cheap. Shipped lots FL-02-0061, FL-02-0064, FL-09-0063 and in-transit FL-02-0068 (CU-F, due 2026-11-28) need your decision. Most of the cost is replacement of shipped lots, which rests on an unconfirmed cause.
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
> The suspected cause survives my checks: both stations in band from 9 to 23 October, no complaint on any sibling. The weak point is the ranking of the PL-09 lots. Final inspections IR-00197 and IR-00199 record SL-SR-025 as component lot of the inferred lots FL-09-0066 and FL-09-0067; IR-00209 records none for FL-09-0070. Middle therefore holds two lots with a record pointing away from SL-SR-024, stops a delivery for one, and leaves free in WH-09 the one lot no record speaks for. Broad costs EUR 91,338 against EUR 91,146, EUR 192 more, against EUR 17,880 exposure. The proposal cites none of these three records.
Its alternative scope (named by the challenger "broad"): 8 lots (FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063, FL-09-0066, FL-09-0067, FL-09-0070). Priced by the pricing tool: cost EUR 91,338, stock value held EUR 71,040, EUR 43 per day on hold. The scope under challenge: 7 lots, cost EUR 91,146. It adds FL-09-0070.
What the alternative rests on, in the challenger's words:
> Middle plus FL-09-0070 (160 pcs, free and unallocated in WH-09): the only lot with neither a booking nor a component lot on its inspection record, so it is the least cleared lot of the case; priced at EUR 91,338 with one delivery stopped.
On the reach of the broadest option:
> Reasonable for a supplier-lot cause: it covers every lot the genealogy ties or cannot clear. It does not reach rings of SL-SR-024 still in BIN-02-SR08 and BIN-09-SR09, nor SR-12 from other supplier lots; that exposure is unpriced and unknown.

**Against the proposal of the Hethwick Complaint Assistant.** The challenger's counter-argument:
> The five lots are right but the scope stops at the quality system's records. The shop-floor genealogy shows FL-09-0066 and FL-09-0067 drew, unbooked, from BIN-09-SR09, which held SL-SR-024 (inferred), and FL-09-0070 has no seal-ring booking (missing). The proposal gives no link status and never read stock: all three are still in our warehouse, and FL-09-0067 ships to CU-G today at 20:00. The pricing tool puts the five lots at EUR 89,302, not the proposal's estimate, with EUR 63,690 exposure on the three left out. The cause is suspected only: incoming inspection II-0050 passed, though torque and bore data in band leave the seal ring the likeliest suspect.
Its alternative scope (named by the challenger "Middle: verified plus inferred bin lots"): 7 lots (FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063, FL-09-0066, FL-09-0067). Priced by the pricing tool: cost EUR 91,146, stock value held EUR 55,680, EUR 34 per day on hold. The scope under challenge: 5 lots, cost EUR 89,302. It adds FL-09-0066, FL-09-0067.
What the alternative rests on, in the challenger's words:
> Rests on the standard-part stance (cover inferred links): EUR 91,146, which is EUR 1,844 more than the proposed five, against EUR 45,810 exposure on the two inferred lots (unbooked draw from shared bin BIN-09-SR09); it stops DL-00250 (penalty EUR 1,340) and leaves FL-09-0070 out at EUR 17,880 exposure.
On the reach of the broadest option:
> The broadest option adds FL-09-0070 (missing) for EUR 192 more, against EUR 17,880 exposure if left out; that is cheap while it sits free in WH-09. Its reach is reasonable for a supplier-lot cause: a 31-day walk found no further SL-SR-024 lots, and station data is in band. Lots outside it are unpriced.

The challenger has its own registry card and no tool that changes anything. It runs on the model named in the record; this is independence of role and tools, not necessarily of model.

## 6. What nobody knows, and the one check

The investigator, on what is not known:
> Whether SL-SR-024 is actually defective: both inspections passed, no part analysed. Whether FL-09-0066/0067 contain it (bin held other lots too). What FL-09-0070 contains. Storage or handling at CU-E not excluded. Whether rings remain in the bins. Lots outside the broad option are not priced. CU-E's 24 h containment deadline has already passed.
The challenger (against the Traceability Investigator), on what is not known:
> Whether SL-SR-024 is defective at all: II-0050 passed, no ring analysed. What rings FL-09-0070 holds. Whether the SL-SR-025 entries on IR-00197 and IR-00199 are right; they are not bookings and the links stay inferred. Whether open complaint QC-2026-0241 (SR-12 from SUP-Q2, lot SL-SR-021) is related. Storage at CU-E.
The challenger (against the Hethwick Complaint Assistant), on what is not known:
> Whether SL-SR-024 is the cause at all: II-0050 passed on 20 pieces and no hardness value was returned. Which supplier lot the rings in FL-09-0066, FL-09-0067 and FL-09-0070 actually came from. What else BIN-09-SR09 held. Whether FL-02-0064, FL-02-0068 and FL-09-0063 show cracks; no complaint yet.
From the systems, not from an agent:
- Lot FL-09-0066 through SL-SR-024: inferred.
- Lot FL-09-0067 through SL-SR-024: inferred.
- Lot FL-09-0070 through SL-SR-024: missing.
- Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.
The one check that would settle it, as the challenger names it (against the Traceability Investigator):
> Before 20:00, PL-09 opens sample units of FL-09-0070, FL-09-0066 and FL-09-0067 and reads the seal-ring lot marking. SL-SR-024 in FL-09-0070: broad. SL-SR-025 in all three: verified lots suffice and DL-00250 can ship.
The one check that would settle it, as the challenger names it (against the Hethwick Complaint Assistant):
> Before 20:00 today, hardness-test seal rings pulled from FL-09-0066 and FL-09-0067 in WH-09 against retained SL-SR-024 rings. Hard or brittle: the bin link holds, widen. All in specification: the five-lot scope stands for these lots.

## 7. What needs your signature

Nothing below happens without you. No agent can do any of it.
- **The scope.** One of: narrow (5 lots); middle (7 lots); broad (8 lots); the challenger's alternative against the Traceability Investigator (8 lots); the challenger's alternative against the Hethwick Complaint Assistant (7 lots); the suite proposal (5 lots).
- **Confirm or release hold HOLD-001** on lot FL-02-0065 (verified link through SL-SR-024), EUR 15,360 of stock, by 2026-11-27T13:00.
- **Confirm or release hold HOLD-002** on lot FL-09-0066 (inferred link through SL-SR-024), EUR 21,120 of stock, by 2026-11-27T13:00.
- **Hold proposal SIG-001**: lot FL-09-0067 (inferred link through SL-SR-024), 200 units, EUR 19,200 of stock. Not held. A hold would stop 1 delivery(ies), late-delivery penalty EUR 1,340. Sign it (the hold is placed in your name) or decline it.
- **In the warehouse, link missing, not held**: lot FL-09-0070 (160 units, EUR 15,360 of stock) can be neither tied to SL-SR-024 nor cleared of it. No agent may hold it. It can ship unless you hold it.
- **Lots of the recommended scope that have left the warehouse** (any action on them is yours alone): FL-02-0061 (200 at the customer); FL-02-0064 (240 at the customer); FL-02-0068 (200 in transit); FL-09-0063 (180 at the customer).
- **The 8D draft** (D1 to D4 drafted, D5 to D8 open for people; a draft in the quality system, not released). Cause status, from the field: suspected, evidence cited: GL-00551, PD-00209, PD-00031, II-0050, IR-00181. D4 in the investigator's words:
  > Suspected: seal-ring material of supplier lot SL-SR-024 (SUP-Q1) brittle. Basis: the symptom is a material one and process data at PL-02-MC2 and PL-02-AS1 are inside the control band for the complained lot and its neighbours. Not confirmed: incoming inspection II-0050 passed and no ring has been analysed. Next step: material test on returned and retained rings.
- **A draft message to the customer.** Drafted, not sent; no agent can send it:
  > DRAFT, not sent; release only by the Head of Quality Assurance. Dear CU-E team, we acknowledge your complaint QC-2026-0242 on AH-340, lot FL-02-0061, delivery DL-00233 (brittle seal rings cracking at installation). We have traced the seal rings in this lot to one supplier lot and have blocked related stock in our warehouse. The cause is not yet confirmed. Please set aside the remaining units of this lot and, if possible, return several cracked rings and unused units for material analysis. We will inform you of the containment scope and the root-cause findings as they are established.
- **Hand-over line** (to maintenance or supply chain; a line on this page, not a call into another system):
  > Supply chain: supplier SUP-Q1, supplier lot SL-SR-024 (SR-12 seal rings), delivered to PL-02 and PL-09; quarantine any remainder in BIN-02-SR08 and BIN-09-SR09 and request the supplier's material certificate.

## 8. The record

- Page hash (SHA-256 of everything above this section): `98b1660a77f4310f1531abbec7bace2fe181481f5f3dc258c8c3b40a84e8e400`.
- Time: 2026-11-27T09:00, simulated: the scenario's clock, not the wall clock.
- Model behind each agent: quality-traceability: claude-fable-5-2, effort medium; quality-challenger against investigator: claude-fable-5-2, effort medium; quality-challenger against suite: claude-fable-5-2, effort medium.
- Company briefing version: 2026-11-28.2. Ladder rungs in force: hold warehouse lot: Act with check; hold delivery lot: Propose; confirm or release hold: Watch; shipped lot action: Watch; external message: Watch.
- Source of each proposal: three scope options and the 8D draft: Traceability Investigator (agent, registry card quality-traceability); counter-argument and alternative against the Traceability Investigator: Scope Challenger (agent, registry card quality-challenger); counter-argument and alternative against the Hethwick Complaint Assistant: Scope Challenger (agent, registry card quality-challenger); suite proposal: Hethwick Complaint Assistant (the quality suite's own agent: here a stand-in that returns a prepared proposal from a file; it is no language model).
- Agent turns: quality-traceability 5 (handed in), quality-challenger 5 (handed in), quality-challenger 5 (handed in).
- Tokens: 352,462 in, 16,353 out.
- Hand-ins the fixed code did not accept and handed back for correction: 1.
- The Control Tower recorded 90 steps up to this page; chain intact.
- Checked afterwards against the answer key, which no agent was shown: 10 of 10 checks agree.
- What was signed: nothing yet. Signing is a person's command (`python -m qualityscope sign`), not an agent tool. It checks that this page is unchanged and writes what was signed, by whom, when and why, beside it.
