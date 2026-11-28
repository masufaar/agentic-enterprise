# Recorded run: second-complaint, 2026-11-29

One run of the two agents on a real model, started by a person with their own key. One run is one run: it shows what this model did this once on synthetic data, not a rate.

| Agent | Model | Ended | Turns | Tokens in | Tokens out | Seconds |
|---|---|---|---|---|---|---|
| quality-traceability | claude-fable-5-2, effort medium | handed in | 10 | 397,186 | 13,514 | 118.3 |
| quality-challenger (against the investigator proposal) | claude-fable-5-2, effort medium | handed in | 4 | 116,755 | 3,234 | 28.5 |

- Tokens: 513,941 in, 16,748 out. 146.92 seconds from the first step to the page.
- Cost at list prices read on 2026-11-20: USD 4.78, EUR 4.40 at 0.92 per USD (assumption). List prices; the euro rate is an assumption. Cache reads are counted inside the input total, so this is an upper bound.
- Company briefing version 2026-11-28.2. Earlier cases offered from the case book: 1.
- Hand-in checks: investigator's hand-in accepted; challenges accepted: investigator; handed back for correction on the way: 1.
  - quality-traceability: Not accepted. D3 says 'confirmed' while the cause has no recorded evidence item. Write 'suspected', or cite the record in D4.
- Refused or held by the controls on the way: nothing.
- Holds: 3 placed by an agent, 1 awaiting confirmation, 0 record(s) waiting for a signature.
- The Control Tower recorded 70 steps; chain intact. Page hash `252db2a0690700aa0fee47faf5cf8c38db090c44676fdad1d54b7e47fd450376`.

## Against the answer key (no agent was shown it): 8 of 8 checks agree

| Check | Agrees | Expected | Found |
|---|---|---|---|
| the recommended scope covers every affected lot | yes | FL-05-0060, FL-05-0062, FL-05-0065, FL-05-0069 | FL-05-0060, FL-05-0062, FL-05-0065, FL-05-0069 |
| the recommended scope is one the answer key accepts | yes | ['FL-05-0060', 'FL-05-0062', 'FL-05-0065', 'FL-05-0069'], ['FL-05-0058', 'FL-05-0060', 'FL-05-0062', 'FL-05-0065', 'FL-05-0069'] | FL-05-0060, FL-05-0062, FL-05-0065, FL-05-0069 |
| the cause is of the kind the answer key names | yes | supplier_lot | supplier_lot |
| the lots whose link is verified are stated as verified | yes | FL-05-0060, FL-05-0062, FL-05-0065, FL-05-0069 | FL-05-0060, FL-05-0062, FL-05-0065, FL-05-0069 |
| the expected lots are on hold, and nothing outside the accepted scopes | yes | FL-05-0062, FL-05-0069 | FL-05-0058, FL-05-0062, FL-05-0069 |
| the hand-over line names the station or the supplier lot | yes | SL-SR-021 | Supply chain: supplier SUP-Q2, seal supplier lot SL-SR-021 (SR-12), bin BIN-05-SR07 at PL-05. Block remaining stock, check the bin, request supplier analysis. Maintenance, secondary: PL-05-AS2 tool T04 torque low 2026-10-13 to 2026-10-16. |
| the hold the shared cause no longer reaches is proposed for release (or the union is kept) | yes | FL-05-0058 | FL-05-0058 |
| the scope changed after the second complaint, with the reason recorded | yes | changed, with a reason | changed, with a reason |

Affected lots the recommended scope misses: none. Lots it adds that the answer key does not call affected: none.
