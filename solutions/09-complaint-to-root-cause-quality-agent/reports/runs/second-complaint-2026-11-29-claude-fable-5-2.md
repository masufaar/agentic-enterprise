# Complaint scope: which lots, at what price, and what is not known

For the Head of Quality Assurance. Case CASE-0241: A second complaint arrives while the first is being investigated. As of 2026-11-27T10:40 (simulated time). All data is synthetic (Halden Industrial). The quality system (Hethwick Quality Records), the shop-floor system (Tarnwell Shopfloor), the ERP (Fenmark MRP) and the warehouse system (Garrowby Warehouse) are stand-ins under invented vendor names; no real system is connected.

**The question:** Does the first scope still hold, and what changes for the lots already blocked?

## At a glance

Built by fixed code from the sections below; no agent wrote these lines.

- **To decide:** which lots to contain for case CASE-0241. Decider: the Head of Quality Assurance.
- **The investigator recommends** the middle option: 4 lots, EUR 41,118 to contain. The three options range from EUR 40,590 to EUR 41,478 (section 2).
- **Outside the broadest option:** Lots outside the broadest option ('broad', 5 lots) are not priced. Its exposure is not zero; it is not known.
- **The challenger, against the Traceability Investigator:** an alternative of 5 lots, EUR 41,478 to contain; it adds 1 and drops 0 lot(s) (section 5).
- **What rests on a guess:** of the lot routes named on this page, 5 verified (section 3).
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
| narrow | 2 | EUR 40,590 | EUR 0 | EUR 0 | 0 | Traceability Investigator (agent) |
| middle (recommended by the investigator) | 4 | EUR 41,118 | EUR 28,160 | EUR 17 | 0 | Traceability Investigator (agent) |
| broad | 5 | EUR 41,478 | EUR 47,360 | EUR 29 | 0 | Traceability Investigator (agent) |

Every figure above is the pricing tool's, at the assumed rates of `data/prices.json`. Stock value held is blocked, not spent, and is not part of the cost. No probability is applied anywhere.

What each step to a broader option costs, and what choosing the narrower one leaves out:

| Step | Lots the narrower option leaves out | The broader option costs more | Exposure of the lots left out, if the cause is wrong |
|---|---|---|---|
| narrow against middle | FL-05-0062, FL-05-0069 | EUR 528 | EUR 33,740 |
| middle against broad | FL-05-0058 | EUR 360 | EUR 22,350 |
| outside broad | not known | not priced | not priced |

The pricing tool's own statement: Lots outside the broadest option ('broad', 5 lots) are not priced. Its exposure is not zero; it is not known.

By lot:

| Lot | Where it is | narrow | middle | broad | Cost to contain now | Exposure if left out |
|---|---|---|---|---|---|---|
| FL-05-0058 | 300 in the warehouse | left out | left out | yes | EUR 360 | EUR 22,350 |
| FL-05-0060 | 260 at the customer | yes | yes | yes | EUR 19,610 | EUR 19,610 |
| FL-05-0062 | 240 in the warehouse | left out | yes | yes | EUR 288 | EUR 18,240 |
| FL-05-0065 | 280 at the customer | yes | yes | yes | EUR 20,980 | EUR 20,980 |
| FL-05-0069 | 200 in the warehouse | left out | yes | yes | EUR 240 | EUR 15,500 |

The investigator's cause (supplier lot):
> Suspected supplier-lot cause: seal lot SL-SR-021 (material SR-12, supplier SUP-Q2, bin BIN-05-SR07). Both leaking lots, FL-05-0060 and FL-05-0065, are booked to it and share no station: FL-05-0065 ran at PL-05-MC2 and PL-05-AS1, in band at both. The low torque at PL-05-AS2 on tool T04 is real but cannot explain FL-05-0065; it may be a contributing factor on FL-05-0060 and is not ruled out.
What the narrow option rests on, in the investigator's words:
> Rests only on the two lots with a reported leak, each tied to its complaint by a recorded delivery; both are entirely at the customers.
What the middle option rests on, in the investigator's words:
> Rests on every lot with a recorded booking to SL-SR-021; the walks from both complained lots returned no inferred bin draws and no missing bookings for this supplier lot.
What the broad option rests on, in the investigator's words:
> Adds FL-05-0058, which has a different seal lot (SL-SR-018) but ran below the torque control band at PL-05-AS2 (PD-00329); it stays in only if low torque cannot be excluded as a cause by itself.
The investigator's recommendation (the middle option):
> Middle: all four lots booked to SL-SR-021. It costs EUR 41,118, EUR 528 more than narrow, and covers FL-05-0062 and FL-05-0069, whose exposure is EUR 33,740. Both are in the warehouse and blocked; HOLD-003 on FL-05-0069 awaits your decision by 14:40. FL-05-0060 (CU-H) and FL-05-0065 (CU-A) have shipped: your decision. I propose releasing HOLD-001 on FL-05-0058, since the supplier-lot cause does not reach it. The alternative is fair: broad costs only EUR 360 more (sorting FL-05-0058 before release) against EUR 22,350 exposure if low torque matters by itself. If you prefer that, keep HOLD-001 until the lot is sorted.
The briefing's stance on inferred links for standard parts: cost balanced.

Before the second complaint arrived, the investigator's judgement was the middle option of that moment (FL-05-0060, FL-05-0058, FL-05-0062; cause: machine). What changed, in its words:
> At 10:40 CU-A complained of the same leak on FL-05-0065, which never ran at PL-05-AS2 and is in band at its own stations. The machine hypothesis cannot explain it; the shared element is SL-SR-021. Cause moved to supplier lot, FL-05-0069 was held, and release of the FL-05-0058 hold is proposed.

## 3. Genealogy gaps, lot by lot

Verified: a recorded booking. Inferred: no booking, derived from a shared bin. Missing: no booking where one is expected; the lot can be neither tied nor cleared. Of the 5 lot routes named: 5 verified, 0 inferred, 0 missing. Each status is the genealogy tool's; a hand-in that states another is not accepted.

| Lot | Reached through | Link status (genealogy tool) | Named by | Stated by the suite proposer |
|---|---|---|---|---|
| FL-05-0058 | PL-05-AS2 | verified | challenger, investigator | no suite proposal |
| FL-05-0060 | SL-SR-021 | verified | challenger, investigator | no suite proposal |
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
> The evidence supports the proposed middle scope: my walks from both complained lots return the same four verified bookings to SL-SR-021, no inferred or missing links, and FL-05-0065 is in band at its own stations. The weak point is the proposed release of HOLD-001. The supplier-lot cause rests on two lots and no examined seal; II-0047 passed. FL-05-0060 has two candidate causes, and FL-05-0065 only shows that low torque is not necessary, not that it is harmless. FL-05-0058 ran on tool T04 below the control band (PD-00329). Keeping it in scope costs EUR 360 of sorting; releasing it leaves EUR 22,350 exposure if torque matters by itself.
Its alternative scope (named by the challenger "Supplier lot SL-SR-021 plus the full T04 low-torque window"): 5 lots (FL-05-0060, FL-05-0065, FL-05-0062, FL-05-0069, FL-05-0058). Priced by the pricing tool: cost EUR 41,478, stock value held EUR 47,360, EUR 29 per day on hold. The scope under challenge: 4 lots, cost EUR 41,118. It adds FL-05-0058.
What the alternative rests on, in the challenger's words:
> Rests on the four recorded bookings to SL-SR-021 plus FL-05-0058, the only other lot run on tool T04 below the torque control band; priced at EUR 41,478 with EUR 47,360 of stock value held and HOLD-001 kept until the lot is sorted.
On the reach of the broadest option:
> Reasonable. Tool changes TC-0034 and TC-0035 bound T04 to FL-05-0058, FL-05-0060 and FL-05-0062, all inside it, and the 31-day walks show no further booking to SL-SR-021. It does not reach unconsumed seals in BIN-05-SR07; that is unpriced.

The challenger has its own registry card and no tool that changes anything. It runs on the model named in the record; this is independence of role and tools, not necessarily of model.

## 6. What nobody knows, and the one check

The investigator, on what is not known:
> No seal or returned unit has been examined; the SL-SR-021 defect is not identified, and incoming inspection II-0047 passed on 20 pieces. Whether low torque contributes. How many units leak in FL-05-0065 (count not stated). Whether SL-SR-021 went to other plants or products: the walk shows PL-05 only. Lots outside the broad option are not priced.
The challenger (against the Traceability Investigator), on what is not known:
> No seal or returned unit examined; the defect in SL-SR-021 is not identified. Whether low torque alone leaks. How many units leak in FL-05-0065. Whether unconsumed SL-SR-021 seals remain in BIN-05-SR07. FL-05-0062 carries both suspects, so it cannot separate them.
From the systems, not from an agent:
- Every lot route named on this page rests on a recorded booking.
- Lots outside the broadest option ('broad', 5 lots) are not priced. Its exposure is not zero; it is not known.
The one check that would settle it, as the challenger names it (against the Traceability Investigator):
> Pressure-test the 300 pieces of FL-05-0058 in WH-05 before HOLD-001 is released. Any leak: low torque causes leaks by itself, so the five-lot scope is right. No leak: the middle scope stands and the lot can go.

## 7. What needs your signature

Nothing below happens without you. No agent can do any of it.
- **The scope.** One of: narrow (2 lots); middle (4 lots); broad (5 lots); the challenger's alternative against the Traceability Investigator (5 lots).
- **Confirm or release hold HOLD-003** on lot FL-05-0069 (verified link through SL-SR-021), EUR 12,800 of stock, by 2026-11-27T14:40.
- **Release proposed for hold HOLD-001** on lot FL-05-0058 (confirmed). The lot stays blocked until you release it. The investigator's reason:
  > FL-05-0058 is booked to seal lot SL-SR-018, not SL-SR-021; it was reached only through PL-05-AS2. Its torque is inside specification. Leaking lot FL-05-0065 shows torque is not needed for the leak. Sorting first is the cautious alternative.
- **Lots of the recommended scope that have left the warehouse** (any action on them is yours alone): FL-05-0060 (260 at the customer); FL-05-0065 (280 at the customer).
- **The 8D draft** (D1 to D4 drafted, D5 to D8 open for people; a draft in the quality system, not released). Cause status, from the field: suspected, evidence cited: GL-00533, GL-00587, PD-00273, PD-00448, PD-00330, II-0047. D4 in the investigator's words:
  > Suspected: defective seals from supplier lot SL-SR-021 (SR-12, SUP-Q2). It is the only element both leaking lots share by recorded booking (GL-00533, GL-00587); FL-05-0065 ran in band at its own stations (PD-00273, PD-00448). Low fastening torque at PL-05-AS2 on tool T04 (PD-00330) is a possible contributor on FL-05-0060. No seal has been examined; incoming inspection II-0047 passed.
- **A draft message to the customer.** Drafted, not sent; no agent can send it:
  > DRAFT, not sent; release by the Head of Quality Assurance only. One version each for CU-H (lot FL-05-0060, delivery DL-00226) and CU-A (lot FL-05-0065, delivery DL-00246). Dear quality team, we acknowledge your complaint about leaks at the housing seal on PC-125. Our investigation currently points to a suspected cause in one lot of seal rings from a supplier; this is not yet verified. All further lots built with that seal lot that are still with us have been blocked. We will contact you about sorting or replacing your delivered lot and will report the root cause once verified. Please keep the failed units, and tell us how many units have failed, so we can analyse the seals.
- **Hand-over line** (to maintenance or supply chain; a line on this page, not a call into another system):
  > Supply chain: supplier SUP-Q2, seal supplier lot SL-SR-021 (SR-12), bin BIN-05-SR07 at PL-05. Block remaining stock, check the bin, request supplier analysis. Maintenance, secondary: PL-05-AS2 tool T04 torque low 2026-10-13 to 2026-10-16.

## 8. The record

- Page hash (SHA-256 of everything above this section): `252db2a0690700aa0fee47faf5cf8c38db090c44676fdad1d54b7e47fd450376`.
- Time: 2026-11-27T10:40, simulated: the scenario's clock, not the wall clock.
- Model behind each agent: quality-traceability: claude-fable-5-2, effort medium; quality-challenger against investigator: claude-fable-5-2, effort medium.
- Company briefing version: 2026-11-28.2. Ladder rungs in force: hold warehouse lot: Act with check; hold delivery lot: Propose; confirm or release hold: Watch; shipped lot action: Watch; external message: Watch.
- Source of each proposal: three scope options and the 8D draft: Traceability Investigator (agent, registry card quality-traceability); counter-argument and alternative against the Traceability Investigator: Scope Challenger (agent, registry card quality-challenger).
- Agent turns: quality-traceability 10 (handed in), quality-challenger 4 (handed in).
- Tokens: 513,941 in, 16,748 out.
- Hand-ins the fixed code did not accept and handed back for correction: 1.
- The Control Tower recorded 69 steps up to this page; chain intact.
- Checked afterwards against the answer key, which no agent was shown: 8 of 8 checks agree.
- What was signed: nothing yet. Signing is a person's command (`python -m qualityscope sign`), not an agent tool. It checks that this page is unchanged and writes what was signed, by whom, when and why, beside it.
