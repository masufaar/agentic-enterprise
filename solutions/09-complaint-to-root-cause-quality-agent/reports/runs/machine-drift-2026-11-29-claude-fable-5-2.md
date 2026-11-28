# Complaint scope: which lots, at what price, and what is not known

For the Head of Quality Assurance. Case CASE-0243: A loose fastening, and a station that had been drifting. As of 2026-11-27T08:00 (simulated time). All data is synthetic (Halden Industrial). The quality system (Hethwick Quality Records), the shop-floor system (Tarnwell Shopfloor), the ERP (Fenmark MRP) and the warehouse system (Garrowby Warehouse) are stand-ins under invented vendor names; no real system is connected.

**The question:** Which lots does this complaint reach, what does each scope cost, and what is blocked now?

## At a glance

Built by fixed code from the sections below; no agent wrote these lines.

- **To decide:** which lots to contain for case CASE-0243. Decider: the Head of Quality Assurance.
- **The investigator recommends** the middle option: 4 lots, EUR 45,720 to contain. The three options range from EUR 22,560 to EUR 309,440 (section 2).
- **Outside the broadest option:** Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.
- **The challenger, against the Traceability Investigator:** an alternative of 6 lots, EUR 184,690 to contain; it adds 2 and drops 0 lot(s) (section 5).
- **What rests on a guess:** of the lot routes named on this page, 10 verified (section 3).
- **Already blocked:** 2 hold(s), 2 waiting for your confirmation, the value of the stock held and the cost per day in section 4. Nothing releases by itself.
- **Needs your signature:** the scope, 2 hold confirmation(s), 0 release proposal(s) (section 7). The record of this page is section 8.

## 1. The complaint

**QC-2026-0243**, received 2026-11-26T08:05 from customer CU-B: product SC-460 (standard part), delivery DL-00351, lot FL-05-0093; tied to its lot by a recorded delivery: yes. Read from the ERP, not from the complaint.
The defect as described by the customer:
> Cover fastening found loose at incoming inspection; two units leaked at the joint.

## 2. The scope options, by lot and priced

| Option | Lots | Cost to contain | Stock value held | Hold cost per day | Deliveries stopped | Source |
|---|---|---|---|---|---|---|
| narrow | 1 | EUR 22,560 | EUR 0 | EUR 0 | 0 | Traceability Investigator (agent) |
| middle (recommended by the investigator) | 4 | EUR 45,720 | EUR 27,800 | EUR 17 | 0 | Traceability Investigator (agent) |
| broad | 8 | EUR 309,440 | EUR 27,800 | EUR 17 | 0 | Traceability Investigator (agent) |

Every figure above is the pricing tool's, at the assumed rates of `data/prices.json`. Stock value held is blocked, not spent, and is not part of the cost. No probability is applied anywhere.

What each step to a broader option costs, and what choosing the narrower one leaves out:

| Step | Lots the narrower option leaves out | The broader option costs more | Exposure of the lots left out, if the cause is wrong |
|---|---|---|---|
| narrow against middle | FL-05-0089, FL-05-0091, FL-05-0095 | EUR 23,160 | EUR 56,210 |
| middle against broad | FL-05-0087, FL-05-0097, FL-05-0090, FL-05-0092 | EUR 263,720 | EUR 264,570 |
| outside broad | not known | not priced | not priced |

The pricing tool's own statement: Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.

By lot:

| Lot | Where it is | narrow | middle | broad | Cost to contain now | Exposure if left out |
|---|---|---|---|---|---|---|
| FL-05-0087 | 460 at the customer | left out | left out | yes | EUR 71,950 | EUR 71,950 |
| FL-05-0089 | 240 at the customer | left out | yes | yes | EUR 22,560 | EUR 22,560 |
| FL-05-0090 | 280 at the customer | left out | left out | yes | EUR 52,340 | EUR 52,340 |
| FL-05-0091 | 300 in the warehouse | left out | yes | yes | EUR 360 | EUR 14,550 |
| FL-05-0092 | 460 at the customer | left out | left out | yes | EUR 86,630 | EUR 86,630 |
| FL-05-0093 | 240 at the customer | yes | yes | yes | EUR 22,560 | EUR 22,560 |
| FL-05-0095 | 200 in the warehouse | left out | yes | yes | EUR 240 | EUR 19,100 |
| FL-05-0097 | 340 in transit | left out | left out | yes | EUR 52,800 | EUR 53,650 |

The investigator's cause (machine):
> Suspected machine cause: fastening torque at assembly station PL-05-AS1 drifted below the control band on tool PL-05-AS1-T06, from 2026-11-05 to 2026-11-10 (means 23.05, 22.85, 22.6, 22.45 Nm; band 23.2-24.8), ending with tool change TC-0030. All four lots stayed inside specification and passed inspection. Supplier lot SL-BR-023 looks unlikely: its other lots ran in band at PL-05-AS2 and incoming inspection passed, but it is not excluded.
What the narrow option rests on, in the investigator's words:
> Only the complained lot: the one lot with a reported defect and its own out-of-band torque record (PD-00287). Leaves three other out-of-band lots uncovered.
What the middle option rests on, in the investigator's words:
> Every lot whose own torque record at PL-05-AS1 is outside the control band (PD-00285, PD-00286, PD-00287, PD-00288), all on tool T06. Judged by record, not by calendar.
What the broad option rests on, in the investigator's words:
> Adds what cannot be excluded: the in-band lots directly before and after the drift at PL-05-AS1 (FL-05-0087, FL-05-0097, both safety-relevant VB-210), and the two other lots booked to supplier lot SL-BR-023 in case the cause is material after all.
The investigator's recommendation (the middle option):
> Recommend middle, cost EUR 45,720: the four lots with their own out-of-band torque record. Two are in the warehouse and on hold (stock value EUR 27,800); FL-05-0093 (CU-B) and FL-05-0089 (CU-C) are at customers and need your decision. Narrow costs EUR 22,560 but leaves three out-of-band lots with exposure EUR 56,210. Broad costs EUR 309,440, which is EUR 263,720 more, for four lots whose own records are in band; their exposure if the cause is wrong is EUR 264,570. No inferred or missing links exist. A torque re-check on held FL-05-0095 would test the cause cheaply before any customer action.
The briefing's stance on inferred links for standard parts: cost balanced.
The recommendation is narrower than the stance asks for. The investigator's reason:
> SC-460 is standard and middle meets its stance. But FL-05-0087 and FL-05-0097 are safety-relevant VB-210, where the stance is broad; I leave them out because their own torque records are in band. Your call.

## 3. Genealogy gaps, lot by lot

Verified: a recorded booking. Inferred: no booking, derived from a shared bin. Missing: no booking where one is expected; the lot can be neither tied nor cleared. Of the 10 lot routes named: 10 verified, 0 inferred, 0 missing. Each status is the genealogy tool's; a hand-in that states another is not accepted.

| Lot | Reached through | Link status (genealogy tool) | Named by | Stated by the suite proposer |
|---|---|---|---|---|
| FL-05-0087 | PL-05-AS1 | verified | investigator | no suite proposal |
| FL-05-0089 | PL-05-AS1 | verified | challenger, investigator | no suite proposal |
| FL-05-0090 | SL-BR-023 | verified | challenger, investigator | no suite proposal |
| FL-05-0091 | PL-05-AS1 | verified | challenger, investigator | no suite proposal |
| FL-05-0092 | SL-BR-023 | verified | challenger, investigator | no suite proposal |
| FL-05-0093 | PL-05-AS1 | verified | challenger, investigator | no suite proposal |
| FL-05-0093 | QC-2026-0243 | verified | investigator | no suite proposal |
| FL-05-0095 | PL-05-AS1 | verified | investigator | no suite proposal |
| FL-05-0095 | SL-BR-023 | verified | challenger | no suite proposal |
| FL-05-0097 | PL-05-AS1 | verified | investigator | no suite proposal |

## 4. Holds in place

| Hold | Lot | Placed by | Link | Status | Stock value held | Cost per day | So far | Confirm by | Review due | Deliveries waiting |
|---|---|---|---|---|---|---|---|---|---|---|
| HOLD-001 | FL-05-0091 | the investigator (agent) | verified through PL-05-AS1 | placed, awaiting confirmation | EUR 11,400 | EUR 7 | EUR 0 | 2026-11-27T12:00 | 2026-11-29T08:00 | none |
| HOLD-002 | FL-05-0095 | the investigator (agent) | verified through PL-05-AS1 | placed, awaiting confirmation | EUR 16,400 | EUR 10 | EUR 0 | 2026-11-27T12:00 | 2026-11-29T08:00 | none |

Waiting for your confirmation: HOLD-001, HOLD-002.
'Review due' is the hold's expiry: at that time the hold escalates to you and the lot stays blocked. Rule in force (assumptions, `data/ladder.json`): an agent holds at most 3 lots and EUR 150,000 of stock value per case, and 6 lots and EUR 300,000 per day across all cases; the value limits are replaced by the company's own authority limit. Nothing releases by itself.

## 5. The challenger's counter-argument

**Against the proposal of the Traceability Investigator.** The challenger's counter-argument:
> The records mostly support middle: PD-00285 to PD-00288 are below band on T06 and its figures reprice identically. The weak point is the cause. FL-05-0093 and held FL-05-0095 both carry low torque and supplier lot SL-BR-023, so neither separates machine from material. FL-05-0089 (SL-BR-020) and FL-05-0091 (SL-FS-010) had low torque and no reported defect. Torque stayed inside specification, and it stepped from 24.01 to 23.05 between lots with no tool change, which is not a drift. The proposal's own re-check on FL-05-0095 cannot tell the causes apart. FL-05-0090 and FL-05-0092 are GS-515, safety relevant, stance broad; the deviation note names only VB-210.
Its alternative scope (named by the challenger "middle plus supplier lot SL-BR-023"): 6 lots (FL-05-0093, FL-05-0089, FL-05-0091, FL-05-0095, FL-05-0090, FL-05-0092). Priced by the pricing tool: cost EUR 184,690, stock value held EUR 27,800, EUR 17 per day on hold. The scope under challenge: 4 lots, cost EUR 45,720. It adds FL-05-0090, FL-05-0092.
What the alternative rests on, in the challenger's words:
> Rests on the material cause not being separable from the torque cause on the evidence so far, with both added lots safety-relevant GS-515 at CU-H; costs EUR 184,690 (EUR 138,970 more than middle) and leaves FL-05-0087 and FL-05-0097 out with exposure EUR 125,600. FL-05-0095 is also linked via PL-05-AS1 (verified).
On the reach of the broadest option:
> Reasonable for this lot's genealogy: every out-of-band lot on T06, the neighbours either side and all SL-BR-023 lots, every link verified, none inferred or missing. It does not reach PL-05-AS2, where FL-05-0060 ran below band and has an open leak complaint; that is unpriced.

The challenger has its own registry card and no tool that changes anything. It runs on the model named in the record; this is independence of role and tools, not necessarily of model.

## 6. What nobody knows, and the one check

The investigator, on what is not known:
> Not known: whether in-spec low torque actually causes the looseness (no returned part analysed); why T06 drifted; within-lot onset in FL-05-0087; whether VB-210 and TB-705 joints react like SC-460; anything about T06 lots before 2026-10-26, for which process data were not read; lots outside broad are unpriced.
The challenger (against the Traceability Investigator), on what is not known:
> Whether in-spec low torque loosens a joint; no returned part analysed. Why torque stepped down overnight on 2026-11-04/05 with no recorded event. Whether GS-515 lots at CU-H show anything. Whether open leak complaint QC-2026-0241 (FL-05-0060, PL-05-AS2, torque 23.0, below band, PD-00330) is the same mechanism on another station.
From the systems, not from an agent:
- Every lot route named on this page rests on a recorded booking.
- Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.
The one check that would settle it, as the challenger names it (against the Traceability Investigator):
> Check residual torque and leak on held FL-05-0091 (low torque, not SL-BR-023) beside FL-05-0095. 0091 loose: torque cause, middle stands. 0091 tight, 0095 loose: material involved, add FL-05-0090 and FL-05-0092.

## 7. What needs your signature

Nothing below happens without you. No agent can do any of it.
- **The scope.** One of: narrow (1 lots); middle (4 lots); broad (8 lots); the challenger's alternative against the Traceability Investigator (6 lots).
- **Confirm or release hold HOLD-001** on lot FL-05-0091 (verified link through PL-05-AS1), EUR 11,400 of stock, by 2026-11-27T12:00.
- **Confirm or release hold HOLD-002** on lot FL-05-0095 (verified link through PL-05-AS1), EUR 16,400 of stock, by 2026-11-27T12:00.
- **Lots of the recommended scope that have left the warehouse** (any action on them is yours alone): FL-05-0089 (240 at the customer); FL-05-0093 (240 at the customer).
- **The 8D draft** (D1 to D4 drafted, D5 to D8 open for people; a draft in the quality system, not released). Cause status, from the field: suspected, evidence cited: PD-00285, PD-00286, PD-00287, PD-00288, PD-00289, TC-0030. D4 in the investigator's words:
  > Suspected: fastening torque at PL-05-AS1 on tool T06 drifted below the control band over four consecutive lots (FL-05-0089, 0091, 0093, 0095), inside specification, so inspection passed. Normal again after tool change TC-0030. The causal step from low in-spec torque to loose covers is not yet shown on parts.
- **A draft message to the customer.** Drafted, not sent; no agent can send it:
  > DRAFT, not sent, for release by the Head of Quality Assurance. Dear CU-B quality team, we acknowledge complaint QC-2026-0243 on SC-460, lot FL-05-0093, delivery DL-00351. Our process records show fastening torque for this lot below our normal control range, though inside the drawing specification. We suspect, and have not yet confirmed, that this is the cause. Related lots still in our warehouse are blocked. Please quarantine the remaining units of lot FL-05-0093; we will propose sorting or replacement and report the root cause within the period in your supplier manual.
- **Hand-over line** (to maintenance or supply chain; a line on this page, not a call into another system):
  > Maintenance: PL-05-AS1, tool PL-05-AS1-T06, torque drift below control band 2026-11-05T06:18 to 2026-11-10T20:35, ended by TC-0030. Check removed tool, calibration, and why no control-band alarm.

## 8. The record

- Page hash (SHA-256 of everything above this section): `5c5bf1cc80b5c7b0220ea0cff91d3a1d22182b5e10352c8b967508b88562df74`.
- Time: 2026-11-27T08:00, simulated: the scenario's clock, not the wall clock.
- Model behind each agent: quality-traceability: claude-fable-5-2, effort medium; quality-challenger against investigator: claude-fable-5-2, effort medium.
- Company briefing version: 2026-11-28.2. Ladder rungs in force: hold warehouse lot: Act with check; hold delivery lot: Propose; confirm or release hold: Watch; shipped lot action: Watch; external message: Watch.
- Source of each proposal: three scope options and the 8D draft: Traceability Investigator (agent, registry card quality-traceability); counter-argument and alternative against the Traceability Investigator: Scope Challenger (agent, registry card quality-challenger).
- Agent turns: quality-traceability 6 (handed in), quality-challenger 7 (handed in).
- Tokens: 409,314 in, 12,808 out.
- Hand-ins the fixed code did not accept and handed back for correction: 1.
- The Control Tower recorded 68 steps up to this page; chain intact.
- Checked afterwards against the answer key, which no agent was shown: 6 of 6 checks agree.
- What was signed: nothing yet. Signing is a person's command (`python -m qualityscope sign`), not an agent tool. It checks that this page is unchanged and writes what was signed, by whom, when and why, beside it.
