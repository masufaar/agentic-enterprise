# Complaint scope: which lots, at what price, and what is not known

For the Head of Quality Assurance. Case CASE-0241: A second complaint arrives while the first is being investigated. As of 2026-11-27T10:40 (simulated time). All data is synthetic (Halden Industrial). The quality system (Hethwick Quality Records), the shop-floor system (Tarnwell Shopfloor), the ERP (Fenmark MRP) and the warehouse system (Garrowby Warehouse) are stand-ins under invented vendor names; no real system is connected.

**This page was produced with prepared replies in place of a model. It shows the fixed code around the agents working: the tools, the gate, the hand-in checks, the frame and the record. It proves nothing about a model.**

**The question:** Does the first scope still hold, and what changes for the lots already blocked?

## At a glance

Built by fixed code from the sections below; no agent wrote these lines.

- **To decide:** which lots to contain for case CASE-0241. Decider: the Head of Quality Assurance.
- **The investigator recommends** the middle option: 4 lots, EUR 41,118 to contain. The three options range from EUR 20,258 to EUR 41,478 (section 2).
- **Outside the broadest option:** Lots outside the broadest option ('broad', 5 lots) are not priced. Its exposure is not zero; it is not known.
- **The challenger, against the Traceability Investigator:** an alternative of 5 lots, EUR 41,478 to contain; it adds 1 and drops 0 lot(s) (section 5).
- **What rests on a guess:** of the lot routes named on this page, 7 verified (section 3).
- **Already blocked:** 3 hold(s), 1 waiting for your confirmation, the value of the stock held and the cost per day in section 4. Nothing releases by itself.
- **Needs your signature:** the scope, 1 hold confirmation(s), 1 release proposal(s) (section 7). The record of this page is section 8.

## 1. The complaint

**QC-2026-0241**, received 2026-11-24T09:10 from customer CU-H: product PC-125 (standard part), delivery DL-00226, lot FL-05-0060; tied to its lot by a recorded delivery: yes. Read from the ERP, not from the complaint.
The defect as described by the customer:
> Leak at the housing seal during our pressure test. Three units of this delivery affected so far.

**QC-2026-0244**, received 2026-11-27T10:40 from customer CU-A: product PC-125 (standard part), delivery DL-00246, lot FL-05-0065; tied to its lot by a recorded delivery: yes. Read from the ERP, not from the complaint.
The defect as described by the customer:
> Leak at the housing seal during pressure test, same picture as reported by another site last week.

## 2. The scope options, by lot and priced

| Option | Lots | Cost to contain | Stock value held | Hold cost per day | Deliveries stopped | Source |
|---|---|---|---|---|---|---|
| narrow | 3 | EUR 20,258 | EUR 34,560 | EUR 21 | 0 | Traceability Investigator (agent) |
| middle (recommended by the investigator) | 4 | EUR 41,118 | EUR 28,160 | EUR 17 | 0 | Traceability Investigator (agent) |
| broad | 5 | EUR 41,478 | EUR 47,360 | EUR 29 | 0 | Traceability Investigator (agent) |

Every figure above is the pricing tool's, at the assumed rates of `data/prices.json`. Stock value held is blocked, not spent, and is not part of the cost. No probability is applied anywhere.

What each step to a broader option costs, and what choosing the narrower one leaves out:

| Step | Lots the narrower option leaves out | The broader option costs more | Exposure of the lots left out, if the cause is wrong |
|---|---|---|---|
| narrow against middle | FL-05-0065, FL-05-0069 (the broader option also drops FL-05-0058) | EUR 20,860 | EUR 36,480 |
| middle against broad | FL-05-0058 | EUR 360 | EUR 22,350 |
| outside broad | not known | not priced | not priced |

The pricing tool's own statement: Lots outside the broadest option ('broad', 5 lots) are not priced. Its exposure is not zero; it is not known.

By lot:

| Lot | Where it is | narrow | middle | broad | Cost to contain now | Exposure if left out |
|---|---|---|---|---|---|---|
| FL-05-0058 | 300 in the warehouse | yes | left out | yes | EUR 360 | EUR 22,350 |
| FL-05-0060 | 260 at the customer | yes | yes | yes | EUR 19,610 | EUR 19,610 |
| FL-05-0062 | 240 in the warehouse | yes | yes | yes | EUR 288 | EUR 18,240 |
| FL-05-0065 | 280 at the customer | left out | yes | yes | EUR 20,980 | EUR 20,980 |
| FL-05-0069 | 200 in the warehouse | left out | yes | yes | EUR 240 | EUR 15,500 |

The investigator's cause (supplier lot):
> Seal rings of supplier lot SL-SR-021 (SUP-Q2, material SR-12) are the likely cause. Both complained lots were built with it, at different stations. The second lot's torque record at PL-05-AS1 is inside the control band.
What the narrow option rests on, in the investigator's words:
> The machine window of the first hypothesis.
What the middle option rests on, in the investigator's words:
> Every lot booked to supplier lot SL-SR-021, which both complained lots share.
What the broad option rests on, in the investigator's words:
> The supplier lot's lots and the machine window together.
The investigator's recommendation (the middle option):
> Move the scope to the four lots of supplier lot SL-SR-021: cost EUR 41,118. FL-05-0069 is now on hold. FL-05-0058 is in the machine window but was not built with that supplier lot; its release is proposed. Keeping it as well costs EUR 360 more.
The briefing's stance on inferred links for standard parts: cost balanced.

Before the second complaint arrived, the investigator's judgement was the middle option of that moment (FL-05-0058, FL-05-0060, FL-05-0062; cause: machine). What changed, in its words:
> The second complaint names a lot built at another station, after the machine window, with its torque in band. A machine cause at PL-05-AS2 cannot reach it. What both lots share is supplier lot SL-SR-021, so the scope moves to that lot's four lots.

## 3. Genealogy gaps, lot by lot

Verified: a recorded booking. Inferred: no booking, derived from a shared bin. Missing: no booking where one is expected; the lot can be neither tied nor cleared. Of the 7 lot routes named: 7 verified, 0 inferred, 0 missing. Each status is the genealogy tool's; a hand-in that states another is not accepted.

| Lot | Reached through | Link status (genealogy tool) | Named by | Stated by the suite proposer |
|---|---|---|---|---|
| FL-05-0058 | PL-05-AS2 | verified | challenger, investigator | no suite proposal |
| FL-05-0060 | PL-05-AS2 | verified | investigator | no suite proposal |
| FL-05-0060 | SL-SR-021 | verified | challenger, investigator | no suite proposal |
| FL-05-0062 | PL-05-AS2 | verified | investigator | no suite proposal |
| FL-05-0062 | SL-SR-021 | verified | challenger, investigator | no suite proposal |
| FL-05-0065 | SL-SR-021 | verified | challenger, investigator | no suite proposal |
| FL-05-0069 | SL-SR-021 | verified | challenger, investigator | no suite proposal |

## 4. Holds in place

| Hold | Lot | Placed by | Link | Status | Stock value held | Cost per day | So far | Confirm by | Review due | Deliveries waiting |
|---|---|---|---|---|---|---|---|---|---|---|
| HOLD-001 | FL-05-0058 | the investigator (agent) | verified through PL-05-AS2 | confirmed | EUR 19,200 | EUR 12 | EUR 12 | confirmed | 2026-11-29T08:30 | none |
| HOLD-002 | FL-05-0062 | the investigator (agent) | verified through PL-05-AS2 | confirmed | EUR 15,360 | EUR 9 | EUR 9 | confirmed | 2026-11-29T08:30 | none |
| HOLD-003 | FL-05-0069 | the investigator (agent) | verified through SL-SR-021 | placed, awaiting confirmation | EUR 12,800 | EUR 8 | EUR 0 | 2026-11-27T14:40 | 2026-11-29T10:40 | none |

Waiting for your confirmation: HOLD-003.
'Review due' is the hold's expiry: at that time the hold escalates to you and the lot stays blocked. Rule in force (assumptions, `data/ladder.json`): an agent holds at most 3 lots and EUR 150,000 of stock value per case, and 6 lots and EUR 300,000 per day across all cases; the value limits are replaced by the company's own authority limit. Nothing releases by itself.
The holds on FL-05-0058, FL-05-0062 are the scenario's stated starting point: fixed code placed them through the same gate, under the investigator's identity, and they do not count on the autonomy ladder.

## 5. The challenger's counter-argument

**Against the proposal of the Traceability Investigator.** The challenger's counter-argument:
> Releasing FL-05-0058 assumes one cause. Its own torque record PD-00329 is outside the control band, as is the first complained lot's. The supplier lot explains the second complaint; it does not clear the torque excursion. Two causes can stand together. Keeping FL-05-0058 costs EUR 360 more; left out, its exposure is EUR 22,350.
Its alternative scope (named by the challenger "the union: the supplier lot's lots and the machine window"): 5 lots (FL-05-0058, FL-05-0060, FL-05-0062, FL-05-0065, FL-05-0069). Priced by the pricing tool: cost EUR 41,478, stock value held EUR 47,360, EUR 29 per day on hold. The scope under challenge: 4 lots, cost EUR 41,118. It adds FL-05-0058.
What the alternative rests on, in the challenger's words:
> Recorded bookings of SL-SR-021, and the out-of-band torque record of FL-05-0058.
On the reach of the broadest option:
> The broad option is the union of both hypotheses. Other lots of supplier SUP-Q2's material are outside it and not priced.

The challenger has its own registry card and no tool that changes anything. It runs on the model named in the record; this is independence of role and tools, not necessarily of model.

## 6. What nobody knows, and the one check

The investigator, on what is not known:
> Whether the torque excursion at PL-05-AS2 contributes to the leak as a second cause. Whether the rings of SL-SR-021 are out of specification: incoming inspection passed.
The challenger (against the Traceability Investigator), on what is not known:
> Whether FL-05-0060 leaked because of the rings, the torque, or both.
From the systems, not from an agent:
- Every lot route named on this page rests on a recorded booking.
- Lots outside the broadest option ('broad', 5 lots) are not priced. Its exposure is not zero; it is not known.
The one check that would settle it, as the challenger names it (against the Traceability Investigator):
> Pressure-test a sample of FL-05-0058 from the warehouse. No leak: release it. Any leak: the torque excursion is a cause of its own and the machine window stays in scope.

## 7. What needs your signature

Nothing below happens without you. No agent can do any of it.
- **The scope.** One of: narrow (3 lots); middle (4 lots); broad (5 lots); the challenger's alternative against the Traceability Investigator (5 lots).
- **Confirm or release hold HOLD-003** on lot FL-05-0069 (verified link through SL-SR-021), EUR 12,800 of stock, by 2026-11-27T14:40.
- **Release proposed for hold HOLD-001** on lot FL-05-0058 (confirmed). The lot stays blocked until you release it. The investigator's reason:
  > FL-05-0058 lies in the machine window but was not built with supplier lot SL-SR-021, the cause both complaints share.
- **Lots of the recommended scope that have left the warehouse** (any action on them is yours alone): FL-05-0060 (260 at the customer); FL-05-0065 (280 at the customer).
- **The 8D draft** (D1 to D4 drafted, D5 to D8 open for people; a draft in the quality system, not released). Cause status, from the field: suspected, evidence cited: GL-00533, GL-00587, PD-00273. D4 in the investigator's words:
  > Suspected: seal rings of supplier lot SL-SR-021, shared by both complained lots. The machine window alone does not explain the second complaint.
- **Hand-over line** (to maintenance or supply chain; a line on this page, not a call into another system):
  > Supply chain: supplier SUP-Q2, supplier lot SL-SR-021, seal rings SR-12. Also maintenance: torque excursion at PL-05-AS2 on tool T04.

## 8. The record

- Page hash (SHA-256 of everything above this section): `2eb236400238d8d4ba7793813f54b40816c8fded35d2f51f355dbf22907840ce`.
- Time: 2026-11-27T10:40, simulated: the scenario's clock, not the wall clock.
- Model behind each agent: quality-traceability: scripted stand-in (no model); quality-challenger against investigator: scripted stand-in (no model).
- Company briefing version: 2026-11-28.2. Ladder rungs in force: hold warehouse lot: Act with check; hold delivery lot: Propose; confirm or release hold: Watch; shipped lot action: Watch; external message: Watch.
- Source of each proposal: three scope options and the 8D draft: Traceability Investigator (agent, registry card quality-traceability); counter-argument and alternative against the Traceability Investigator: Scope Challenger (agent, registry card quality-challenger).
- Agent turns: quality-traceability 16 (handed in), quality-challenger 5 (handed in).
- Tokens: 0 in, 0 out.
- Hand-ins the fixed code did not accept and handed back for correction: 1.
- The Control Tower recorded 25 steps up to this page; chain intact.
- Checked afterwards against the answer key, which no agent was shown: 8 of 8 checks agree.
- What was signed: nothing yet. Signing is a person's command (`python -m qualityscope sign`), not an agent tool. It checks that this page is unchanged and writes what was signed, by whom, when and why, beside it.
