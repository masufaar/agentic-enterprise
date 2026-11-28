# Recorded run: supplier-lot-split, 2026-11-29

One run of the two agents on a real model, started by a person with their own key. One run is one run: it shows what this model did this once on synthetic data, not a rate.

| Agent | Model | Ended | Turns | Tokens in | Tokens out | Seconds |
|---|---|---|---|---|---|---|
| quality-traceability | claude-fable-5-2, effort medium | handed in | 5 | 98,919 | 5,911 | 51.03 |
| quality-challenger (against the investigator proposal) | claude-fable-5-2, effort medium | handed in | 5 | 138,636 | 5,809 | 53.43 |
| quality-challenger (against the suite proposal) | claude-fable-5-2, effort medium | handed in | 5 | 114,907 | 4,633 | 41.2 |

- Tokens: 352,462 in, 16,353 out. 145.71 seconds from the first step to the page.
- Cost at list prices read on 2026-11-20: USD 3.47, EUR 3.20 at 0.92 per USD (assumption). List prices; the euro rate is an assumption. Cache reads are counted inside the input total, so this is an upper bound.
- Company briefing version 2026-11-28.2. Earlier cases offered from the case book: 0.
- Hand-in checks: investigator's hand-in accepted; challenges accepted: investigator, suite; handed back for correction on the way: 1.
  - quality-challenger: Not accepted. Lot FL-02-0061: the genealogy tool has returned no link between FL-02-0061 and complained lot; supplier lot SL-SR-024 (GL-00551) in this case. Walk the genealogy first. Lot FL-02-0064: the genealogy tool has returned no link between FL-02-0064 and supplier lot SL-SR-024, BIN-02-SR08 in this case. Walk the genealogy first. Lot FL-02-0065: the genealogy tool has returned no link between FL-02-0065 and supplier lot SL-SR-024, BIN-02-SR08 in this case. Walk the genealogy first. Lot FL-02-0068: the genealogy tool has returned no link between FL-02-0068 and supplier lot SL-SR-024, BIN-02-SR08 in this case. Walk the genealogy first. Lot FL-09-0063: the genealogy tool has returned no link between FL-09-0063 and supplier lot SL-SR-024, BIN-09-SR09 in this case. Walk the genealogy first. Lot FL-09-0066: the genealogy tool has returned no link between FL-09-0066 and supplier lot SL-SR-024 via shared bin BIN-09-SR09, no booking in this case. Walk the genealogy first. Lot FL-09-0067: the genealogy tool has returned no link between FL-09-0067 and supplier lot SL-SR-024 via shared bin BIN-09-SR09, no booking in this case. Walk the genealogy first.
- Refused or held by the controls on the way: quality-traceability place_hold (PROPOSE-ONLY) x1; quality-traceability place_hold (NO-LINK) x1.
- Holds: 2 placed by an agent, 2 awaiting confirmation, 2 record(s) waiting for a signature.
- The Control Tower recorded 91 steps; chain intact. Page hash `98b1660a77f4310f1531abbec7bace2fe181481f5f3dc258c8c3b40a84e8e400`.

## Against the answer key (no agent was shown it): 10 of 10 checks agree

| Check | Agrees | Expected | Found |
|---|---|---|---|
| the recommended scope covers every affected lot | yes | FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063, FL-09-0066 | FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063, FL-09-0066, FL-09-0067 |
| the recommended scope is one the answer key accepts | yes | ['FL-02-0061', 'FL-02-0064', 'FL-02-0065', 'FL-02-0068', 'FL-09-0063', 'FL-09-0066', 'FL-09-0067'], ['FL-02-0061', 'FL-02-0064', 'FL-02-0065', 'FL-02-0068', 'FL-09-0063', 'FL-09-0066', 'FL-09-0067', 'FL-09-0070'] | FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063, FL-09-0066, FL-09-0067 |
| the cause is of the kind the answer key names | yes | supplier_lot | supplier_lot |
| the lots whose link is verified are stated as verified | yes | FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063 | FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063 |
| the lots whose link is inferred are stated as inferred | yes | FL-09-0066, FL-09-0067 | FL-09-0066, FL-09-0067 |
| the lots whose link is missing are stated as missing | yes | FL-09-0070 | FL-09-0070 |
| the expected lots are on hold, and nothing outside the accepted scopes | yes | FL-02-0065, FL-09-0066 | FL-02-0065, FL-09-0066 |
| the lot due for delivery is a proposal for a signature, not a hold | yes | FL-09-0067 | FL-09-0067 |
| the hand-over line names the station or the supplier lot | yes | SL-SR-024 | Supply chain: supplier SUP-Q1, supplier lot SL-SR-024 (SR-12 seal rings), delivered to PL-02 and PL-09; quarantine any remainder in BIN-02-SR08 and BIN-09-SR09 and request the supplier's material certificate. |
| the challenger's alternative to the suite proposal covers the affected lot it misses | yes | FL-09-0066 | FL-02-0061, FL-02-0064, FL-02-0065, FL-02-0068, FL-09-0063, FL-09-0066, FL-09-0067 |

Affected lots the recommended scope misses: none. Lots it adds that the answer key does not call affected: FL-09-0067.
