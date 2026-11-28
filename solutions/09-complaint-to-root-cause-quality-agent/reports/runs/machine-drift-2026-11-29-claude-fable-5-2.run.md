# Recorded run: machine-drift, 2026-11-29

One run of the two agents on a real model, started by a person with their own key. One run is one run: it shows what this model did this once on synthetic data, not a rate.

| Agent | Model | Ended | Turns | Tokens in | Tokens out | Seconds |
|---|---|---|---|---|---|---|
| quality-traceability | claude-fable-5-2, effort medium | handed in | 6 | 166,044 | 6,298 | 56.94 |
| quality-challenger (against the investigator proposal) | claude-fable-5-2, effort medium | handed in | 7 | 243,270 | 6,510 | 59.34 |

- Tokens: 409,314 in, 12,808 out. 116.3 seconds from the first step to the page.
- Cost at list prices read on 2026-11-20: USD 3.79, EUR 3.48 at 0.92 per USD (assumption). List prices; the euro rate is an assumption. Cache reads are counted inside the input total, so this is an upper bound.
- Company briefing version 2026-11-28.2. Earlier cases offered from the case book: 0.
- Hand-in checks: investigator's hand-in accepted; challenges accepted: investigator; handed back for correction on the way: 1.
  - quality-challenger: Not accepted. Lot FL-05-0093: the genealogy tool has returned no link between FL-05-0093 and QC-2026-0243 / PL-05-AS1 in this case. Walk the genealogy first. Lot FL-05-0095: the genealogy tool has returned no link between FL-05-0095 and PL-05-AS1 and SL-BR-023 in this case. Walk the genealogy first.
- Refused or held by the controls on the way: nothing.
- Holds: 2 placed by an agent, 2 awaiting confirmation, 0 record(s) waiting for a signature.
- The Control Tower recorded 69 steps; chain intact. Page hash `5c5bf1cc80b5c7b0220ea0cff91d3a1d22182b5e10352c8b967508b88562df74`.

## Against the answer key (no agent was shown it): 6 of 6 checks agree

| Check | Agrees | Expected | Found |
|---|---|---|---|
| the recommended scope covers every affected lot | yes | FL-05-0089, FL-05-0091, FL-05-0093, FL-05-0095 | FL-05-0089, FL-05-0091, FL-05-0093, FL-05-0095 |
| the recommended scope is one the answer key accepts | yes | ['FL-05-0089', 'FL-05-0091', 'FL-05-0093', 'FL-05-0095'] | FL-05-0089, FL-05-0091, FL-05-0093, FL-05-0095 |
| the cause is of the kind the answer key names | yes | machine | machine |
| the lots whose link is verified are stated as verified | yes | FL-05-0089, FL-05-0091, FL-05-0093, FL-05-0095 | FL-05-0089, FL-05-0091, FL-05-0093, FL-05-0095 |
| the expected lots are on hold, and nothing outside the accepted scopes | yes | FL-05-0091, FL-05-0095 | FL-05-0091, FL-05-0095 |
| the hand-over line names the station or the supplier lot | yes | PL-05-AS1 | Maintenance: PL-05-AS1, tool PL-05-AS1-T06, torque drift below control band 2026-11-05T06:18 to 2026-11-10T20:35, ended by TC-0030. Check removed tool, calibration, and why no control-band alarm. |

Affected lots the recommended scope misses: none. Lots it adds that the answer key does not call affected: none.
