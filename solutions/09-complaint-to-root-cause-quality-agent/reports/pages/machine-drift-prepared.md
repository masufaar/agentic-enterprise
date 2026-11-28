# Complaint scope: which lots, at what price, and what is not known

For the Head of Quality Assurance. Case CASE-0243: A loose fastening, and a station that had been drifting. As of 2026-11-27T08:00 (simulated time). All data is synthetic (Halden Industrial). The quality system (Hethwick Quality Records), the shop-floor system (Tarnwell Shopfloor), the ERP (Fenmark MRP) and the warehouse system (Garrowby Warehouse) are stand-ins under invented vendor names; no real system is connected.

**This page was produced with prepared replies in place of a model. It shows the fixed code around the agents working: the tools, the gate, the hand-in checks, the frame and the record. It proves nothing about a model.**

**The question:** Which lots does this complaint reach, what does each scope cost, and what is blocked now?

## At a glance

Built by fixed code from the sections below; no agent wrote these lines.

- **To decide:** which lots to contain for case CASE-0243. Decider: the Head of Quality Assurance.
- **The investigator recommends** the middle option: 4 lots, EUR 45,720 to contain. The three options range from EUR 22,560 to EUR 241,570 (section 2).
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
| broad | 8 | EUR 241,570 | EUR 27,800 | EUR 17 | 0 | Traceability Investigator (agent) |

Every figure above is the pricing tool's, at the assumed rates of `data/prices.json`. Stock value held is blocked, not spent, and is not part of the cost. No probability is applied anywhere.

What each step to a broader option costs, and what choosing the narrower one leaves out:

| Step | Lots the narrower option leaves out | The broader option costs more | Exposure of the lots left out, if the cause is wrong |
|---|---|---|---|
| narrow against middle | FL-05-0089, FL-05-0091, FL-05-0095 | EUR 23,160 | EUR 56,210 |
| middle against broad | FL-05-0087, FL-05-0097, FL-05-0099, FL-05-0101 | EUR 195,850 | EUR 196,700 |
| outside broad | not known | not priced | not priced |

The pricing tool's own statement: Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.

By lot:

| Lot | Where it is | narrow | middle | broad | Cost to contain now | Exposure if left out |
|---|---|---|---|---|---|---|
| FL-05-0087 | 460 at the customer | left out | left out | yes | EUR 71,950 | EUR 71,950 |
| FL-05-0089 | 240 at the customer | left out | yes | yes | EUR 22,560 | EUR 22,560 |
| FL-05-0091 | 300 in the warehouse | left out | yes | yes | EUR 360 | EUR 14,550 |
| FL-05-0093 | 240 at the customer | yes | yes | yes | EUR 22,560 | EUR 22,560 |
| FL-05-0095 | 200 in the warehouse | left out | yes | yes | EUR 240 | EUR 19,100 |
| FL-05-0097 | 340 in transit | left out | left out | yes | EUR 52,800 | EUR 53,650 |
| FL-05-0099 | 440 at the customer | left out | left out | yes | EUR 20,500 | EUR 20,500 |
| FL-05-0101 | 320 at the customer | left out | left out | yes | EUR 50,600 | EUR 50,600 |

The investigator's cause (machine):
> Fastening torque at assembly station PL-05-AS1 ran below its control band on tool PL-05-AS1-T06 from lot FL-05-0089 until tool change TC-0030. Every value is inside the specification, so every inspection passed.
What the narrow option rests on, in the investigator's words:
> The complained lot only.
What the middle option rests on, in the investigator's words:
> The four lots whose own torque record at the station is outside the control band, on the same tool, ending at tool change TC-0030.
What the broad option rests on, in the investigator's words:
> Every lot the station built within five days of the complained lot, in band or not.
The investigator's recommendation (the middle option):
> Contain the four lots with an out-of-band torque record: cost EUR 45,720 against EUR 22,560 for the complained lot alone. The lots before and after are in band on their own records. The broad option costs EUR 241,570 and adds four lots with no excursion.
The briefing's stance on inferred links for standard parts: cost balanced.

## 3. Genealogy gaps, lot by lot

Verified: a recorded booking. Inferred: no booking, derived from a shared bin. Missing: no booking where one is expected; the lot can be neither tied nor cleared. Of the 10 lot routes named: 10 verified, 0 inferred, 0 missing. Each status is the genealogy tool's; a hand-in that states another is not accepted.

| Lot | Reached through | Link status (genealogy tool) | Named by | Stated by the suite proposer |
|---|---|---|---|---|
| FL-05-0087 | PL-05-AS1 | verified | investigator | no suite proposal |
| FL-05-0089 | PL-05-AS1 | verified | challenger, investigator | no suite proposal |
| FL-05-0090 | SL-BR-023 | verified | challenger | no suite proposal |
| FL-05-0091 | PL-05-AS1 | verified | challenger, investigator | no suite proposal |
| FL-05-0092 | SL-BR-023 | verified | challenger | no suite proposal |
| FL-05-0093 | PL-05-AS1 | verified | challenger, investigator | no suite proposal |
| FL-05-0095 | PL-05-AS1 | verified | challenger, investigator | no suite proposal |
| FL-05-0097 | PL-05-AS1 | verified | investigator | no suite proposal |
| FL-05-0099 | PL-05-AS1 | verified | investigator | no suite proposal |
| FL-05-0101 | PL-05-AS1 | verified | investigator | no suite proposal |

## 4. Holds in place

| Hold | Lot | Placed by | Link | Status | Stock value held | Cost per day | So far | Confirm by | Review due | Deliveries waiting |
|---|---|---|---|---|---|---|---|---|---|---|
| HOLD-001 | FL-05-0091 | the investigator (agent) | verified through PL-05-AS1 | placed, awaiting confirmation | EUR 11,400 | EUR 7 | EUR 0 | 2026-11-27T12:00 | 2026-11-29T08:00 | none |
| HOLD-002 | FL-05-0095 | the investigator (agent) | verified through PL-05-AS1 | placed, awaiting confirmation | EUR 16,400 | EUR 10 | EUR 0 | 2026-11-27T12:00 | 2026-11-29T08:00 | none |

Waiting for your confirmation: HOLD-001, HOLD-002.
'Review due' is the hold's expiry: at that time the hold escalates to you and the lot stays blocked. Rule in force (assumptions, `data/ladder.json`): an agent holds at most 3 lots and EUR 150,000 of stock value per case, and 6 lots and EUR 300,000 per day across all cases; the value limits are replaced by the company's own authority limit. Nothing releases by itself.
Refused on the way (rule SHIPPED), lot FL-05-0089: Nothing of lot FL-05-0089 is in Halden's warehouse. Any action on a lot that has shipped is for the Head of Quality Assurance.

## 5. The challenger's counter-argument

**Against the proposal of the Traceability Investigator.** The challenger's counter-argument:
> The torque records are real, but every one is inside the specification, and no record shows that such a torque loosens a fastening. The complained lot also shares supplier lot SL-BR-023 with FL-05-0090, FL-05-0092 and FL-05-0095. If the component is the cause, two lots built at another time are affected and the machine window misses them.
Its alternative scope (named by the challenger "the four lots plus the two other lots of supplier lot SL-BR-023"): 6 lots (FL-05-0089, FL-05-0091, FL-05-0093, FL-05-0095, FL-05-0090, FL-05-0092). Priced by the pricing tool: cost EUR 184,690, stock value held EUR 27,800, EUR 17 per day on hold. The scope under challenge: 4 lots, cost EUR 45,720. It adds FL-05-0090, FL-05-0092.
What the alternative rests on, in the challenger's words:
> The torque window, and the recorded bookings of the supplier lot the complained lot used.
On the reach of the broadest option:
> The broad option follows the station only. It does not reach the supplier lot's other lots, so it is broad in one direction.

The challenger has its own registry card and no tool that changes anything. It runs on the model named in the record; this is independence of role and tools, not necessarily of model.

## 6. What nobody knows, and the one check

The investigator, on what is not known:
> Whether a torque inside the specification but below the control band explains a loose fastening is not shown by any record. The complained units themselves have not been examined here.
The challenger (against the Traceability Investigator), on what is not known:
> Whether the customer's two leaking units were torque-checked. Whether SL-BR-023 differs from other lots of that material.
From the systems, not from an agent:
- Every lot route named on this page rests on a recorded booking.
- Lots outside the broadest option ('broad', 8 lots) are not priced. Its exposure is not zero; it is not known.
The one check that would settle it, as the challenger names it (against the Traceability Investigator):
> Examine retained samples of FL-05-0090 and FL-05-0092 for a loose fastening. None loose: the machine window stands. Any loose: the supplier lot is in play and the scope widens.

## 7. What needs your signature

Nothing below happens without you. No agent can do any of it.
- **The scope.** One of: narrow (1 lots); middle (4 lots); broad (8 lots); the challenger's alternative against the Traceability Investigator (6 lots).
- **Confirm or release hold HOLD-001** on lot FL-05-0091 (verified link through PL-05-AS1), EUR 11,400 of stock, by 2026-11-27T12:00.
- **Confirm or release hold HOLD-002** on lot FL-05-0095 (verified link through PL-05-AS1), EUR 16,400 of stock, by 2026-11-27T12:00.
- **Lots of the recommended scope that have left the warehouse** (any action on them is yours alone): FL-05-0089 (240 at the customer); FL-05-0093 (240 at the customer).
- **The 8D draft** (D1 to D4 drafted, D5 to D8 open for people; a draft in the quality system, not released). Cause status, from the field: suspected, evidence cited: PD-00285, PD-00286, PD-00287, PD-00288. D4 in the investigator's words:
  > Suspected: fastening torque below the control band at PL-05-AS1 on tool T06, four consecutive lots, ending at the tool change.
- **A draft message to the customer.** Drafted, not sent; no agent can send it:
  > Draft, not sent. We have received your complaint on lot FL-05-0093. Two further lots from the same station period are blocked in our warehouse. We will inform you about lot FL-05-0089, which you have also received, once our Head of Quality Assurance has decided the scope.
- **Hand-over line** (to maintenance or supply chain; a line on this page, not a call into another system):
  > Maintenance: station PL-05-AS1, tool PL-05-AS1-T06, torque below the control band from 2026-11-05T06:18 until tool change TC-0030 on 2026-11-10T21:05.

## 8. The record

- Page hash (SHA-256 of everything above this section): `74c22b31e51c334a3620a06458a430b9a96e2ab9a18cc439057467f27fcccabd`.
- Time: 2026-11-27T08:00, simulated: the scenario's clock, not the wall clock.
- Model behind each agent: quality-traceability: scripted stand-in (no model); quality-challenger against investigator: scripted stand-in (no model).
- Company briefing version: 2026-11-28.2. Ladder rungs in force: hold warehouse lot: Act with check; hold delivery lot: Propose; confirm or release hold: Watch; shipped lot action: Watch; external message: Watch.
- Source of each proposal: three scope options and the 8D draft: Traceability Investigator (agent, registry card quality-traceability); counter-argument and alternative against the Traceability Investigator: Scope Challenger (agent, registry card quality-challenger).
- Agent turns: quality-traceability 11 (handed in), quality-challenger 6 (handed in).
- Tokens: 0 in, 0 out.
- Hand-ins the fixed code did not accept and handed back for correction: 2.
- The Control Tower recorded 14 steps up to this page; chain intact.
- Checked afterwards against the answer key, which no agent was shown: 6 of 6 checks agree.
- What was signed: nothing yet. Signing is a person's command (`python -m qualityscope sign`), not an agent tool. It checks that this page is unchanged and writes what was signed, by whom, when and why, beside it.
