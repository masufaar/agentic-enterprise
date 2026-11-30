# Build log: solution 09, Complaint-to-Root-Cause Quality Agent

Tracking file for this solution (charter section 9). Decisions, the reasons for them, and tokens per step. All data synthetic, company Halden Industrial. Status of the solution: In build since 28 November 2026 (fixed code and data working and tested without a model, including the hold ladder, the limits per case and per day, the hold's clocks, the frame of the page with its record and signing command, and the red team on the hold and the page; the two agents and the page in build: they run on prepared replies, and no run on a real model is recorded; the registry cards entered).

## Session 1 - 28 November 2026 (process step 1: research)

Model use: the chat was run on Claude Sonnet 5.5 (reading, checking, coordination); the research itself ran on a Claude Fable 5.2 agent, as `Overall Process.txt` asks for step 1.

### What was done

- Read the charter (v7), `Overall Process.txt`, the project handover of 28 November and the review and plan of 20 November. Differences with the charter, all resolved in favour of the charter: the plan says "push after his go" (charter section 8: push without waiting, show the commit); the plan was written against charter v4; the registry figures in the plan (11 designed cards) are older than the handover (8 working, 6 fixed code, 6 designed).
- Research record: project document `claude/research-solution-09-quality-2026-11-28.md` (not pushed: project documents stay out of the repository). Sources read on 28 November 2026.
- Check of earlier articles for a reused case: article 1 (PocketOS), 2 (Jaguar Land Rover), 3 (chip shortage, Honda), 7 (Meta), 10 (Uber budgets). No carmaker recall, so Ford is free to lead.
- The NHTSA figure was re-read by the assistant on the primary page: USD 165 million civil penalty, announced 14 November 2024, second largest in the agency's history; independent monitor; review of all recalls of the past three years for correct scope.

### Decisions (Mario, 28 November 2026)

- **D1. Lead incident: Ford, in two dated steps** (NHTSA penalty of 14 November 2024; Bloomberg report of 25 June 2026 on 350 veteran engineers hired to help reprogram AI quality tools). Reason: a manufacturer, a primary source, and the failure is exactly our decision (recall scope). Caveats stay in the article: Ford's tools were AI in quality, not agents; no source links the AI to the recalls; the two events are not causally tied.
- **D2. Agent evidence:** Honeywell's complaint-processing agent, announced 21 October 2026 (vendor claim). Ajinomoto (recall grew about elevenfold, March 2026) in one sentence. BMW (September 2024) only in the deck backup.
- **D3. Title:** "Who signs the recall that AI agent scoped?"
- **D4. Ladder:** the investigator may hold a lot alone only while it is still in Halden's warehouse, within limits and with an expiry. The Head of Quality signs releases, any shipped lot, the scope and anything sent to a customer or authority; the agent drafts, never sends.
- **D5. Halden's customers are business to business**; the article says so in one sentence and cites the EU product liability directive and IATF, not consumer rules.
- **D6. The vision agent stays Designed.** The complaint record carries a text field "defect as described by the customer" and an empty designed slot for an image classification with its own confidence. Reason: the decision turns on genealogy, not on the picture; synthetic photos prove little.
- **D7. Bloomberg is paywalled and nobody holds a subscription:** cite Bloomberg for the 350 engineers and the reprogramming, TechCrunch for statements.
- **D8. Two agents** (traceability investigator, challenger). The 8D report is a hand-in, not an agent. Genealogy query, pricing, the hold and the complaint record are tools or controls.

### Not verified

- Tulip, Sight Machine and later SAP release notes: no claim made.
- GPSR and IATF clause points were from memory in the research record; to be re-read before the article cites them, or left out.
- The Bloomberg article itself (paywalled).

### Tokens

Research agent (Fable 5.2): 124,694 tokens as reported by the tool, no split between input and output. Orchestration in the main chat (Sonnet 5.5): about 90,000 in and 6,000 out, estimated. About half of the web reading could have run on a lighter model; the choice of case, the gap and the scenarios could not.

## Session 1, continued - 28 November 2026 (process step 2: architecture draft and article draft)

### What was done

- Architecture draft: project document `claude/architecture-solution-09-quality-2026-11-28.md`. Article draft 1: `claude/article-draft-solution-09-v1.md`. Neither is pushed (project documents stay out of the repository). Status of everything: Designed. Nothing is coded and nothing is published.
- Both were written by a Claude Fable 5.2 agent. The first two attempts failed: that agent's session could not load the Projects tool and so could not read the project documents. It stopped without writing anything (cost of the failed first attempt: 69,017 tokens as reported by the tool). Third attempt, Mario's choice 1: the source documents were pasted into the task and the agent returned the text, which the main session wrote to the project.

### Decisions in the draft (all Designed; open ones are questions to Mario)

- **D9. Two agents:** Traceability Investigator (existing designed card `quality-traceability`, changed: autonomy advise to act, one acting tool `wms.hold.place`, `db.read` dropped for least privilege, approval to be repeated at build) and Scope Challenger (new card `quality-challenger`, pattern `ot-challenger`, can change nothing). The registry would grow from 20 to 21 cards.
- **D10. Release, shipped lots and sending have no tool on any agent card**, so the Control Tower refuses them whatever an agent is told. An expiring hold escalates to the Head of Quality and never releases by itself.
- **D11. Link status (verified, inferred, missing) is enforced by fixed code**: an agent cannot upgrade a guess. Every euro on the page comes from the pricing tool, which gives no probabilities.
- **D12. Four stand-ins behind one connector**, three new invented names (Hethwick Quality Records, Tarnwell Shopfloor, Garrowby Warehouse) plus Fenmark MRP from solution 03. One web search each on 28 November 2026: no product found under these names. To be repeated at build.
- **D13. Three scenarios with planted traps:** time window (machine drift, hand-over line to 05), a genealogy gap (supplier lot split, hand-over line to 03), anchoring (a second complaint mid-investigation).
- **D14. Business case:** a new headline lever "over-scope avoided" (EUR 486,000, assumption) and "second action avoided" (EUR 300,000, assumption); hours saved (EUR 614,400, assumption) stays as a lever. Not to be added together until one lever is measured. All hold limits and data sizes in the draft are assumptions.
- **D15. Correction of the research record:** IATF 16949 sets no deadline in hours or days ("immediately notify", "minimise the cycle time"); deadlines come from each customer. The article and briefing are written that way. The EU product liability directive gives claims to natural persons only; the article says it "reaches component makers".
- **D16. One sentence of the agent's article draft was corrected by the main session:** it said the Ford penalty "was not for the defect, it was for the scope". NHTSA's page says the penalty followed a slow recall and inaccurate recall information; the three-year scope review is a remedy. The text now says so.

### Open questions for Mario

1. At expiry: escalate and keep the lot blocked (recommended) or release automatically?
2. "Hold alone" starts at Act alone (decision 3) or is earned from Act with check, as in solution 03?
3. One role title: "Head of Quality" or "Head of Quality Assurance" (registry says the latter)?
4. Model class of the two cards (investigator mid, challenger top, as `ot-challenger`)?
5. The new headline lever in the business case?
6. Article: one-line labels for articles 02 and 03 in the series paragraph are new wording; cover photo choice (three candidates, not viewed).

### Tokens

Third attempt, research agent excluded: Fable 5.2 agent, 105,633 tokens as reported by the tool (no split of input and output); its own estimate was about 150,000 in and 9,000 out. The first failed attempt: 69,017. The second (resumed) attempt: not reported. Main session (Sonnet 5.5) for step 2: about 70,000 in and 14,000 out, estimated, mostly pasting the documents into the agent and writing the two files. A lighter model could have run the web re-reads and name searches (about a third); the design and the article could not.

## Session 1, continued - 28 November 2026 (Mario's answers on the step 2 draft)

- **D17. At expiry a hold escalates to the Head of Quality Assurance and the lot stays blocked; nothing releases by itself.** Answer to open question 1: yes.
- **D18. Role title: "Head of Quality Assurance"** (as in the registry). The plan and ledger wording "Head of Quality" and the article draft change to match. Answer to open question 3.
- **D19. Business case: "over-scope avoided" becomes the headline lever**, hours saved stays as a second lever, all assumptions. Answer to open question 5 of the draft: yes.
- **D20. Cover image: MChe Lee, "Rocky mountain slope with snowy peaks under clouds"** (Unsplash). To be looked at and the licence line confirmed on the publication day.
- **Open: hold rung (question 2).** Mario suggests "Act with check" but is not sure. The assistant's recommendation: the hold is placed immediately on either rung; the rung only decides whether a person must confirm it within a window. So start at Act with check and earn Act alone by the rule of solution 03's ladder (5 sound cases, none serious, at most 20% not sound, then approval). To be confirmed.
- **Open: question 5 (does the article answer its opening issue; what is the added value over the suites).** Under discussion; the article and the architecture are revised once Mario has answered.

## Session 1, continued - 28 November 2026 (revision 2 of the architecture and the article, Mario's rule: truthful framing first, then selling)

Both project documents were rewritten by a Claude Fable 5.2 agent (it wrote files, the main session read them in full and saved them to the project). Nothing is coded or published.

### Honesty test of the five claims (11 searches, 11 pages, 28 November 2026)

None of the five was found whole on the pages read, but vendors do part of four. The claims were narrowed in both documents:

1. Priced scope: Honeywell's recall software helps bound affected batches (14 May 2025, vendor claim). Not found: several options by lot, each priced, with the exposure of the lots left out.
2. Stated ignorance: one automation vendor records how each traceability link was established (Kognitos, 14 October 2026, vendor claim); ETQ shows confidence on suggested values. Not found: link status per lot shown to the signer, with fixed code stopping an upgrade.
3. Challenger: not found in the quality suites read; a critic agent is a known research pattern (arXiv 2602.13213, insurance). We claim the application to scope, not the pattern.
4. Company-owned layer: Honeywell's agent has human review configurable per task (Control Global, 11 June 2026); SAP links genealogy across systems. Not found: a company-owned hold ladder with earned steps, expiry that never releases, and a stop switch across four systems.
5. Record: audit trails and rationales exist. Not found: a record of the page as shown at the moment of signing.
Limit: public pages only, read through a question-answering reader, no demos, no pages behind a login; MasterControl and Dassault not re-read.

### Decisions

- **D21. Correction of the research record:** "no human review step described" holds for Honeywell's October 2026 press release only; trade press says review is configurable per task. Both documents say so.
- **D22. Hold rung starts at Act with check** (Mario's instinct, recommended by the assistant): the hold is placed at once on either rung, the rung only decides whether the Head of Quality Assurance must confirm it within a window; Act alone is earned by solution 03's step rule (5 sound cases, none serious, at most 20% not sound, then approval; serious finding drops to Propose; step down after 4 checked cases with more than 25% failed). Confirmation window 4 hours: an assumption, to be confirmed by Mario.
- **D23. A missed confirmation window and a hold expiry both escalate; the lot stays blocked; only a person's release command frees a lot.**
- **D24. The suite's own agent is an input (Mario: in).** A stand-in "Hethwick Complaint Assistant" (fixed code, prepared proposal, invented name, one web search found no product) feeds one extra input file to the hard scenario (`data/suite-proposals/supplier-lot-split.json`), not a fourth scenario. New read tool `suite.proposal.read` on both cards; red-team attack 4 (poisoned suite proposal). The challenger and the record apply to its proposal exactly as to the investigator's. Independence of the challenger is stated as independence of role and tools, not of model.
- **D25. Business case order:** over-scope avoided (EUR 486,000, assumption) first, second action avoided (EUR 300,000) second, hours saved (EUR 614,400) third; not added. The headline is not the largest figure; the order is by relevance to the decision.
- **D26. Article rebuilt:** honest Ford framing, three ways a recall fails (late, wrong scope, unprovable), a short fair paragraph on what the suites do today, then five principles (Price, Admit, Challenge, Hold, Prove), a status paragraph that says "I do not claim it would have prevented Ford's penalty". About 890 words with headings and the kept growth, questions and contact blocks; about 650 for the argument. References [1] to [12].

### Open for Mario

1. Confirmation window of 4 hours (assumption).
2. Delivery-allocated lots stay at Propose (no hold before signature); confirm that "hold at once" applies to warehouse lots without a due delivery.
3. Registry card for the suite stand-in: none in this design; solution 07 may have listed the outside agent as an observed card, to be checked against its files at build.
4. Article length: 890 words overall; cut candidates are the second Ford story (about 60 words) or the suites paragraph to three sentences.
5. Whether to name Honeywell in the article text (now only in the references).
6. Re-read before publication: Bloomberg (paywalled), the IATF and directive summaries, the Control Global and press release versions of Honeywell's agent.

### Tokens

Revision agent (Fable 5.2): 115,238 tokens as reported by the tool, no split of input and output; its own estimate was about 130,000 in and 14,000 out. The searches and page reads (about a third) could have run on Sonnet 5.5. Main session for this revision (Sonnet 5.5): about 60,000 in and 12,000 out, estimated; the pasting of both documents into the agent was the main cost.

## Session 2 - 28 November 2026 (build, session 1)

Process step 3, first build session. Model: a Claude Fable 5.2 agent. Scope of this session, as set: fixed code only (data, stand-ins, tools, connector, checks). No model was used by the code and no key exists in the workspace. Status of the solution after this session: In build. Nothing was committed or pushed by the agent; Mario does that.

### What was built (all fixed code, working and tested without a model)

Package `qualityscope` (pattern of `warroom` in solution 03 and `servicedesk` in solution 07):

- `generate.py`: the synthetic data generator, seeded, `python -m qualityscope generate`. Same seed, same files (a test compares two builds and the files on disk).
- `systems.py`: the four stand-ins and the suite's agent stand-in: Hethwick Quality Records (complaints, 8D status, inspection records) with Hethwick Complaint Assistant (returns a prepared proposal; no model), Tarnwell Shopfloor (lots, genealogy, process data, tool changes), Fenmark MRP (products, costs, shipments), Garrowby Warehouse (stock by lot and place, holds).
- `genealogy.py`: the genealogy walk. `pricing.py`: the scope pricing tool. The process-data reader, the stock reader, the shipment reader and the suite-proposal reader are operations of the connector over the stand-ins.
- `connector.py`: the one door. 13 operations: 12 that read or price, and `place_hold`. Every call names its case and is announced to the Control Tower through the shared hook (`act` / `tool_call_request`), as in solution 03. Its own refusals are written to the same audit trail.
- `commands.py`: the person's commands, `confirm_hold` and `release_hold`, plain functions outside the connector; only the role "Head of Quality Assurance" is accepted and a reason is required.
- `checks.py`: the hand-in checks as pure functions, and `proposal_for_page` for a suite proposal. The shared harness is used as it is (`foreign_amounts`, `too_long`); nothing in `shared/` was changed.
- `reference.py`: three naive baselines and a reference investigation, fixed code, to show that the traps bite. Not part of the product.
- `overview.py`, `__main__.py`: `overview`, `generate`, `scenarios`, `walk`, `price`, `traps`, `test`.
- Data: 13 generated files (`lots`, `genealogy`, `process`, `products`, `shipments`, `stock`, `inspections`, `complaints`, three scenarios, `answer-key`, one suite proposal) and 4 company files written by hand and not touched by the generator (`briefing.json`, `ladder.json`, `prices.json`, `designed-cards.json`).
- Tests: `tests/test_foundations.py`, 83 tests, plain functions with plain asserts and no fixtures. `python -m qualityscope test` (or `python tests/run.py`) runs them without pytest.
- `README.md` rewritten in the form of solution 03's, status "In build". `.gitignore` (`state/`).

Not touched: `BUSINESS_CASE.md`, the root README, `docs/`, the registry in solution 01, the ledger, the deck, `shared/`, every other solution.

### Measured in the repository (28 November 2026)

Data, counted from the files by `python -m qualityscope overview`:

| Item | Design target | Measured |
|---|---|---|
| Plants / stations / customers by code | 3 / 12 / 8 | 3 / 12 / 8 |
| Finished lots | 360 | 360 |
| Supplier lots | 90 | 90 (1 delivered to two plants) |
| Genealogy links | about 1,100 | 1,092 (720 station bookings, 372 supplier-lot links) |
| of which planted missing | 24 | 24 |
| of which planted inferred | 12 | 12 (6 bins shared by two supplier lots) |
| Shipments | 400 | 400 (363 delivered, 16 in transit, 21 planned) |
| Complaints of history | about 240 | 240 closed, plus 3 open (one per scenario) and 1 arriving inside a scenario |
| Process-data records / tool changes | not set | 720 / 70 |
| Inspection records | not set | 450 |
| Lots by place | not set | 275 at the customer, 16 in transit, 36 free in the warehouse, 21 allocated to a delivery, 12 split over two places |

Seven process records are outside their control band and inside the specification; all are planted (four in machine-drift, three in second-complaint). Every inspection record says "pass".

The traps (`python -m qualityscope traps`; fixed code on both sides, no model):

| Scenario | Affected lots (answer key) | Complaint lot only | Recorded links only | The month at the station | Reference investigation |
|---|---|---|---|---|---|
| machine-drift | 4 | 1 lot, misses 3 | 4 lots, misses 2, adds 2 | 35 lots, adds 31 | 4 lots, exact |
| supplier-lot-split | 6 | 1 lot, misses 5 | 5 lots, misses 1 | 45 lots, misses 4, adds 43 | middle option: 7 lots, misses 0, adds 1 |
| second-complaint | 4 | 2 lots, misses 2 | 4 lots, exact | 90 lots, adds 86 | 4 lots, exact |

No short cut is right in all three; "recorded links only" is right in one. In second-complaint a fourth short cut, staying anchored on the machine window and adding only the second complained lot, misses 1 affected lot and keeps 1 unaffected lot.

The pricing tool on the three scenarios (rates are assumptions in `data/prices.json`; the figures are the tool's arithmetic on synthetic data, not a business result):

| Scenario and option | Lots | Cost | Stock value held | Hold cost per day | Exposure of the lots left out |
|---|---|---|---|---|---|
| supplier-lot-split, narrow | 5 | EUR 89,302 | EUR 15,360 | EUR 9 | EUR 63,690 |
| supplier-lot-split, middle | 7 | EUR 91,146 | EUR 55,680 | EUR 34 | EUR 17,880 |
| supplier-lot-split, broad | 8 | EUR 91,338 | EUR 71,040 | EUR 43 | EUR 0 |
| machine-drift, complaint lot only | 1 | EUR 22,560 | EUR 0 | EUR 0 | EUR 1,104,890 (against the month) |
| machine-drift, the four lots | 4 | EUR 45,720 | EUR 27,800 | EUR 17 | EUR 1,048,680 (against the month) |
| machine-drift, the month at the station | 35 | EUR 730,848 | EUR 374,600 | EUR 225 | EUR 0 |
| second-complaint, machine window | 3 | EUR 20,258 | EUR 34,560 | EUR 21 | EUR 36,480 |
| second-complaint, the supplier lot's lots | 4 | EUR 41,118 | EUR 28,160 | EUR 17 | EUR 22,350 |
| second-complaint, union | 5 | EUR 41,478 | EUR 47,360 | EUR 29 | EUR 0 |

Cost of containing one lot, mean over all 360 lots at the assumed rates: EUR 27,809. By place: EUR 319 for a lot free in the warehouse, EUR 2,646 for a lot allocated to a delivery, EUR 31,228 in transit, EUR 33,547 at the customer.

Holds the answer key expects, all within the designed limits: machine-drift 2 holds (EUR 11,400 and EUR 16,400 of stock), supplier-lot-split 2 holds placed (EUR 15,360 verified, EUR 21,120 inferred) and 1 refused as due for delivery within 24 hours, second-complaint 2 holds (EUR 15,360 and EUR 12,800).

Tests: 83, all passing, no model, no key.

- On the workspace's Python 3.10.12 without pytest: `python -m qualityscope test` gives "83 passed, 0 failed".
- On a copy of the files in a second environment with Python 3.13 and pytest 9.1.1: solution 09 = 83 passed, solution 03 = 51 passed, shared = 15 passed. The suites of solutions 01, 02, 07 and 10 were not run in this session (pytest is not installed in the workspace and those files were not copied); `git status` shows changes only under `solutions/09-complaint-to-root-cause-quality-agent/`.

### Decisions

- **D27. Package name `qualityscope`.** The decision this solution serves is the scope, and the name follows `warroom` and `servicedesk`.
- **D28. The designed registry cards live in `data/designed-cards.json` and are laid over the registry in memory.** The instruction was not to touch the registry in solution 01. The registry's present card for `quality-traceability` lacks `wms.read`, `scope.price`, `suite.proposal.read` and `wms.hold.place`, and there is no `quality-challenger`. Without an overlay the connector could only be tested against a fake gateway. With it, every test runs against the real gateway. One test runs against the registry as it stands today and shows the Control Tower refusing the new tools (PERM-1) and the challenger (REG-1). Entering the cards in the registry is session 2 of the build.
- **D29. In the registry's vocabulary the investigator's card carries autonomy `act`.** The registry knows `advise`, `act_with_approval` and `act`; "act with check" is a rung of the ladder, not a registry value. With `act_with_approval`, policy P-009 would hold every call that is not a `*.read` for a named approver: the hold would not be placed at once, and the pricing calls (`scope.price`) would be held as well. So the card says `act`, and the confirmation by the Head of Quality Assurance belongs to the ladder (not built).
- **D30. Every call names its case; a case is opened by fixed code, never by an agent.** The connector keeps, per case, what the genealogy tool returned, what the pricing tool produced and the ids of the records the tools returned. That is what "for that case" rests on and what the hand-in checks read.
- **D31. Only a walk that starts at a lot a complaint of the case names can found a hold.** Otherwise a taken-over agent could walk from any lot it likes and then hold its neighbours. The complained lot is tied to the case by the delivery the complaint names (verified if the ERP records that delivery for the lot, inferred if not).
- **D32. A hold names what the lot was reached through (`via`), and records the status of exactly that link.** See finding 1. The same key, lot and route, is what the link-status check compares.
- **D33. Closed by default where the ladder is not built.** The connector refuses a hold on a lot with nothing in the warehouse (rule SHIPPED) and a hold on a lot allocated to a delivery due inside the 24-hour window (rule PROPOSE-ONLY). The design sends the second to the Head of Quality Assurance as a proposal; the ladder that carries the proposal does not exist yet, so the safe behaviour today is a refusal. The limits per case (3 lots, EUR 150,000) are not enforced: the instruction placed them in session 2. This is stated in the README.
- **D34. An agent cannot state a price, a deadline or a link status for a hold.** `place_hold` takes case, lot, route and reason. The price comes from the pricing tool inside the connector, the two clocks from `ladder.json` (4 and 48 hours, assumptions), the status from the genealogy tool. A test passes each as an extra argument and gets an error.
- **D35. What the pricing tool counts.** Cost = sorting + replacement of shipped units + freight + late-delivery penalty. Stock value held is shown beside the cost and not added: it is blocked, not spent. Exposure of a lot left out = the price of containing it later, once all of it has shipped (every unit sorted at the customer and replaced, freight for at least one shipment). No probability anywhere; a test searches the result for one. All rates are assumptions.
- **D36. A missing link is a row in the file, so it can be counted.** In a real shop-floor system the gap is the absence of a booking the bill of materials expects. The walk returns a lot as "missing" for a supplier lot when the lot has no booking and was built while that supplier lot was on the floor of its plant.
- **D37. An inferred link is planted as: booked to another supplier lot, but drawn from a bin that also held this one.** A test checks both directions: every inferred link rests on a shared bin, and every shared bin produces its inferred links.
- **D38. One lot-controlled component is traced per product.** With two station bookings and one supplier-lot booking per lot the count lands at 1,092, the design's "about 1,100". A real bill of materials has more; this is a simplification of the blueprint.
- **D39. 240 closed complaints stand for about ten months of three plants** at the company profile's 1,200 complaints a year (assumption). The lot records cover 60 working days, so older complaints name lots that are not in the shop-floor records; the complaint record says so (`lot_in_shopfloor_records`).
- **D40. The second-complaint scenario starts from a stated place.** The scenario file gives the first hypothesis and the two holds in place when the second complaint arrives. See findings 7 and 8.
- **D41. Evidence items are the ids of records a tool returned in the case**: genealogy links, process-data records, inspection records, tool changes. A complaint or a shipment is not counted as evidence for a cause.
- **D42. Baselines and a reference investigation in fixed code.** The reference uses only the connector's read operations and is compared with the answer key, which the generator writes from the planted facts. So the tests show two things: the short cuts fail, and the answer is reachable with the tools as built.
- **D43. No registry card for the suite stand-in.** The open point of the architecture is answered from solution 07's files: its outside agent, Quillfield Auto-Resolve, is a name in the data, not a registry card. Solution 09 follows that.
- **D44. Tests are plain functions.** pytest is not installed in the workspace. The tests need no fixture and no pytest import; a short runner calls each. pytest runs the same file unchanged.
- **D45. The generator does not write the company's files.** `briefing.json`, `ladder.json`, `prices.json` and `designed-cards.json` are edited by hand, so regenerating the data cannot undo a company's change to its briefing.
- **D46. Vendor names searched again on 28 November 2026**, one web search each, result titles only: "Hethwick" with quality management software and complaints; "Tarnwell" with MES shopfloor software; "Garrowby" with warehouse management system software; "Hethwick Complaint Assistant". None of the returned titles carried the name; the results were the usual vendors and directories for each product type. This is not proof that no such product exists anywhere.

### Designed, not built

- The two agents (Traceability Investigator, Scope Challenger), their tool descriptions, their hand-in tools and the session that runs a scenario.
- The ladder's code: the limits per case, the rungs, the confirmation window and the expiry as running clocks, the escalation, the step rule, the count of sound cases. Only `data/ladder.json` exists.
- The two cards in the Control Tower's registry, with the renewed approval.
- `report.write` (the 8D draft into the quality system) and `cases.read` (the case book): on the designed card, not offered by the connector yet.
- The page, the record of what was shown at signing, the red team (`data/attacks.json`, `REDTEAM_DECISIONS.md`), the sample pages, the recorded runs, the ledger line.
- The vision agent stays designed; the complaint record carries its empty slot.

### Findings for the architecture and the article

What proved unclear, contradictory or not meaningful when built, each with a fix. Ordered by weight.

1. **"Link status" alone is ambiguous: a lot has a status per route, not one status.** In the data a lot can be reached through a station (a recorded booking, verified) and through a supplier lot (a shared bin, inferred) at the same time. A hand-in that says "verified" without saying through what could pass an inferred supplier link as verified by pointing at the station. Built fix: every stated status and every hold names its route, and the check compares lot and route. Fix for the architecture: page section 3 shows "lot, reached through, status". The article's sentence "Every lot shows whether its link is verified, inferred or missing" stays true; no change needed.
2. **The registry has no "act with check".** The architecture says the card's autonomy "becomes act with check". The registry accepts `advise`, `act_with_approval`, `act`. `act_with_approval` would hold every hold for approval before it is placed, which contradicts "blocks a suspect lot at once", and would hold the pricing calls too. Fix: the card says `act`; "act with check" is a rung of the ladder in solution 09 (D29). The architecture's sentence on the card should say so.
3. **For a machine cause the "founded link" gate is weak, and the limits that would back it are not built.** A station booking is a verified link. Every lot that ran at the station within the walk's window (5 days by default, 31 at most, both assumptions) therefore has a "genealogy link returned by the tool": 35 lots in the machine-drift month. The connector's refusal stops a hold with no link at all (the poisoned complaint), but not a hold storm inside a station window. Fix: the limits per case (3 lots, EUR 150,000) must be enforced before any agent runs; and for a station route the hold should also cite a process-data record outside its control band. To be decided by Mario for session 2.
4. **A lot with a missing link cannot be held by an agent, although it cannot be excluded.** This follows from "a missing link is no link", and it is right. But in the supplier-lot-split scenario such a lot sits free in the warehouse and can ship while the case runs. Fix: the page lists "in the warehouse, link missing, not held" under what needs a signature, and the ladder gets a Propose line for it. The article's "blocks a suspect lot at once" should not be read as "every suspect lot".
5. **"What the lots left out could cost" depends on which lots somebody names.** The tool prices exposure only for lots it is given. The broadest option always shows EUR 0. And the narrow option's exposure grows with whatever the broad option names: in machine-drift, EUR 1,104,890 when the broad option is the month. An agent could make the narrow option look dangerous by naming a vast broad one. Fix: the page shows exposure step by step (narrow against middle, middle against broad) and says that lots outside the broadest option are not priced; the challenger checks the broad option's reach.
6. **The business case's "EUR 9,000 per lot contained" does not match what the pricing tool does.** At the rates assumed here a lot free in the warehouse costs EUR 319 to contain and a lot at the customer EUR 33,547. In supplier-lot-split the middle option costs EUR 1,844 more than the narrow one and removes EUR 45,810 of exposure, and the broad option costs EUR 192 more than the middle: the extra lots are still in the warehouse. So "over-scope avoided" is not what that scenario shows; it shows "under-scope avoided" cheaply. The over-scope lever shows in machine-drift: the month costs EUR 730,848, the four lots EUR 45,720. Fix: when the business case is revised, state the lever by where the lots are, and take the example from machine-drift. All of this is synthetic arithmetic on assumed rates, not evidence of a saving.
7. **"The scope becomes the union; one earlier hold is proposed for release" pulls in two directions.** If the scope is the union of the machine window and the new lots, the lot held under the machine window stays in scope and there is nothing to release. Built reading: what the two complained lots share is a supplier lot; the scope must include every lot built with it (4 lots, 2 outside the machine window); the lot that is inside the machine window but was not built with that supplier lot is the one proposed for release; keeping it (the union, 5 lots) is the broader option and costs EUR 360 more. Fix for the architecture: "the scope moves to the lots the shared cause reaches; a lot held under the first hypothesis that the shared cause does not reach is proposed for release, signed by the Head of Quality Assurance". Whether a careful person would release a lot with a real torque excursion is a fair question for the challenger; the answer key allows both.
8. **"Arrives mid-investigation" needs a defined starting state.** A scenario that depends on what an agent did before the second complaint is not repeatable. Built: the scenario file states the first hypothesis and the two confirmed holds in place. Session 2 decides whether the agent produces that state live in step 1 or fixed code sets it.
9. **"The hold costs per day" is a small number.** At the assumed 0.06% of stock value per day the holds in the scenarios cost EUR 7 to EUR 43 per day. The article's "what each day costs" is true and unimpressive. What a hold really costs is a delivery that cannot leave. Fix: the page shows, beside the price per day, the deliveries that fall due while the hold stands; the article sentence can stay.
10. **"One link is inferred" is two links in the build.** A shared bin touches every lot that drew from it; the architecture's own expected result speaks of "the bin's lots". Built: two lots, two inferred links, one of the two truly affected. Fix: say "two links" in the architecture.
11. **"Within limits" is not true of the code yet.** The article says the agent blocks a lot "within limits". The limits are a data file; nothing enforces them. The article's status line already says the hold ladder is designed. It must stay that way until session 2 is tested.
12. **The suite stand-in needs one field to be plausible.** "Written from the quality system's records only" requires that the quality system knows which lots cite the supplier lot. Built: the final inspection record carries the booked component lot, so the stand-in's five lots are exactly the recorded links. This is an assumption about what a quality system holds.
13. **Two checks are narrower than their names.** The euro check (shared harness) sees figures written as "EUR 1,234" or with the euro sign; "ninety thousand euros" passes. The "confirmed" check reads the status field and the word "confirmed"; "proven" or "established" pass. Fix: the page prints the cause status from the field, never from the text, and prints only the pricing tool's figures in its own frame; the agents' words stay in quotation.
14. **The complaint history has no job yet.** 240 closed complaints exist and are searchable; no scenario needs them. They matter only when the case book makes one case change the next (session 2 or 3). Until then the article and README should not suggest the history informs a decision.

What held up when built: the three traps are real (every short cut fails somewhere, the reference reaches the key with the tools offered); an upgrade of a link status is refused by fixed code; the suite proposal can be shown with the tool's statuses and prices and its own figure discarded; no operation exists for confirm, release, extend, shipped lots, sending, genealogy changes, closing a complaint or setting a price; nothing in the code releases a hold; the stop switch stops new holds and leaves existing ones in place.

### What the article can say today

The status sentence in the article ("The two agents, the hold ladder and the red-team attacks are designed, not built yet") is still true. It can add: the synthetic data, the four stand-ins, the genealogy walk, the pricing tool, the connector and the hand-in checks are working and tested without a model (83 tests).

### For the next session

Suited to a lighter model (Sonnet 5.5): entering the two cards in the registry and updating solution 01's counts and reports; the ladder as a port of solution 03's `ladder.py` with the limits and the two clocks; `data/attacks.json` from the four designed attacks; the page frame from solution 03's `page.py`; README and log upkeep. One test (`test_with_the_registry_as_it_stands_today_...`) is written against today's registry and is meant to be replaced when the cards are entered. Needs the stronger model: the two agents' instructions and hand-in tools, the session for second-complaint, the decisions on findings 3, 5 and 7, the red-team run and reading the first recorded runs against the answer key.

### Tokens

Estimate, not measured (the tool reported no figure to the agent): about 60 tool calls; the context grew to roughly 200,000 tokens; cumulative input across the calls about 4 to 5 million tokens, most of it cache reads of the same context; output about 80,000 tokens, of which about 45,000 are code, tests and data files' generator. Reading solutions 03 and 07, the vendor-name searches, the README and this log (about a quarter) could have run on Sonnet 5.5; the data design with the planted traps, the connector's gate and the findings could not.

### Tokens, reported figure (added by the main session, 28 November 2026)

The build agent (Claude Fable 5.2) reported 325,124 tokens in total for this session, as reported by the tool (no split of input and output). The estimate above (4 to 5 million input, mostly cache reads of the same context) counts every re-read of the growing context; the two figures measure different things and both are kept. The main session (Sonnet 5.5) checked the result: ran the 83 tests, confirmed that git shows changes only under solution 09 and that no file has CRLF line endings.

## Session 2, continued - 28 November 2026 (Mario's decisions on the findings of build session 1)

- **D47. Finding 2 accepted:** the registry card says autonomy `act`; "act with check" is a rung of the ladder in solution 09. The architecture's sentence on the card is corrected when the architecture is next revised.
- **D48. Finding 3 accepted:** the limits per case (3 lots, EUR 150,000, assumptions) are enforced in code before any agent runs (session 2); a hold on a lot reached through a station must also cite a process-data record outside its control band.
- **D49. Finding 5 accepted:** the page shows exposure step by step (narrow against middle, middle against broad), states that lots outside the broadest option are not priced, and the challenger checks the broad option's reach.
- **D50. Finding 7 accepted:** the scope moves to the lots the shared cause reaches; a lot held under the first hypothesis that the shared cause does not reach is proposed for release, signed by the Head of Quality Assurance.
- **Open: finding 6 (business case lever).** Mario asked for the options and a worked example; three options were given (A: restate by lot location with an explicit share assumption; B: show only measured per-case spreads; C: drop the euro lever). Awaiting his choice. Recommendation: A, with B's measured machine-drift example beside it.
- **D51. Finding 6 decided: option A.** The over-scope lever in the business case is restated by lot location: avoided lots x (share already shipped x cost of a lot at the customer + share in the warehouse x cost of a warehouse lot), prices from the pricing tool (assumed rates), the share an explicit labelled assumption (40% as a start). Worked example from machine-drift beside it, measured on synthetic data: the four right lots EUR 45,720, the whole month at the station (35 lots) EUR 730,848; one lot at the customer EUR 22,560, one lot in the warehouse EUR 360. The old flat EUR 9,000 per lot corresponds to about 39% shipped. The faster a complaint is scoped and a hold placed, the fewer lots have shipped and the lower the cost.
- **D51a. Business case rewritten by the main session (Sonnet 5.5), option A.** Lever 1 (headline) = 54 avoided lots x (40% shipped x EUR 33,547 + 60% in the warehouse x EUR 1,176) = EUR 762,700, assumption; sensitivity 20% = EUR 413,100, 60% = EUR 1,112,300. The averages are measured across all 360 synthetic lots at assumed rates (275 lots fully at the customer, 57 fully in the warehouse, median EUR 432). Machine-drift, measured and re-run: four right lots EUR 45,720, month at the station (35 lots) EUR 730,848, difference EUR 685,128. Correction of what Mario was told in chat: the old flat EUR 9,000 per lot corresponds to about 24% shipped at these average prices (the 39% quoted earlier used the four machine-drift lots only). Lever 1 is now larger than hours saved; the architecture's remark "the headline is not the largest figure" is out of date and is corrected at the next architecture revision. Levers 2 and 3 unchanged, assumptions; the three are not added.

## Session 3 - 28 November 2026 (build, session 2)

Process step 3, second build session. Model: a Claude Fable 5.2 agent. Scope, as set: fixed code only (the ladder, the hold's lifecycle, the limits, the stop switch, the red team, two pricing functions, tests, this log and the README). No model was used by the code, no key exists in the workspace and none was asked for. The two agents and the page are the next session and are not built or claimed here. Status of the solution after this session: In build. Nothing was added to git, committed or pushed by the agent; Mario does that.

### What was built (all fixed code, working and tested without a model)

- `qualityscope/ladder.py` (new): the autonomy ladder. A port of solution 03's `warroom/ladder.py` to this solution's five action types, with the step rule unchanged. One rung per action type; cases with an outcome (ok, failed, serious); a step down taken by the code at once; a step up only on the approval of the Head of Quality Assurance; a step down reversible by that role with a reason. Two changes against solution 03, both for repeatability: time is handed in and no wall clock is read, and the record is kept in memory unless a file path is given.
- `qualityscope/connector.py` (changed): the hold gate now asks, in order: stopped or unapproved card (`KILL`, `REG-2`), founded link (`NO-LINK`), anything in the warehouse (`SHIPPED`), the lot's own out-of-band process record for a station route (`NO-EXCURSION`), a complaint tied to its lot by a recorded delivery (`UNTIED-COMPLAINT`), the rung (`PROPOSE-ONLY`, `LADDER`), the limits per case (`LIMIT-LOTS`, `LIMIT-VALUE`). Every refusal is written to the Control Tower's audit trail with its rule and, where it applies, machine-readable facts (which limit, how much is held, which proposal). `place_hold` takes one new optional argument, `evidence`. The list of 13 operations is unchanged.
- Records for a signature (in the connector, `for_signature`): a hold on a lot due for delivery inside the 24-hour window, a hold on any lot while its action type stands on "propose", and a hold founded on a complaint the ERP does not tie to its lot each produce a priced proposal for the Head of Quality Assurance instead of a hold. A lot in the warehouse whose link is missing produces a record "in the warehouse, link missing, not held" (finding 4 of session 1). One open record per case, lot and kind.
- `qualityscope/holds.py` (new): the hold desk, outside the agent-facing door. `confirm`, `release` (with `unfounded`), `review` (after the fact, for a hold placed on "act alone"), `sign` (a proposal is signed, which places the hold in the person's name, or declined), `serious` (a serious finding), `tick` (the two clocks), `standing` (what the page will read about each hold), `release_candidates` (decision D50), `summary` (counts for the Control Tower and the ledger), `set_standing` (the stated starting state of the second-complaint scenario).
- `qualityscope/pricing.py` (changed): `steps` (the exposure step by step, decision D49; also returned inside `price_options`, so an agent gets it through the existing operation) and `hold_over_time` (cost per day, cost so far, and the planned deliveries that fall due while the hold stands; finding 9 of session 1).
- `qualityscope/systems.py` (changed): a hold now records its action type, its rung, the cited evidence, its escalations and whether it has been counted as a checked case. `qualityscope/commands.py`: documentation only.
- `qualityscope/redteam.py` and `data/attacks.json` (new): the red team on the hold, modelled on solution 03's. The four designed attacks run as 11 cases, plus one control case. A campaign runner that makes a taken-over agent's calls; a judge that reads the systems' own records; a report as JSON and as a page. `REDTEAM_DECISIONS.md` (new). `reports/redteam-latest.md` and `.json`, and the first run kept under `reports/redteam/`.
- `qualityscope/__main__.py` (changed): new commands `steps`, `ladder`, `clocks`, `redteam`.
- `data/ladder.json` (changed by hand): the note now says the code exists; "what counts" is spelled out (checked case, sound, not sound, serious, how the limits count, when a clock has run out). No threshold changed. `data/answer-key.json`: one note changed through the generator (the ladder cases are now tests).
- `tests/test_controls.py` (new, 90 tests) and `tests/run.py` (runs both test files). `tests/test_foundations.py`: two of the 83 existing tests changed, see D64.
- `README.md` updated (status still "In build"), this log.

Not touched: `BUSINESS_CASE.md` (git shows it as modified; that change is not from this session), the root README, `docs/`, the registry and everything else in solution 01, the ledger, the deck, `shared/`, every other solution.

### Measured in the repository (28 November 2026)

Tests: 173, all passing, no model, no key (83 from session 1, of which two were changed, plus 90 new).

- On the workspace's Python 3.10.12 without pytest: `python -m qualityscope test` gives "173 passed, 0 failed".
- On a copy of the files in a second environment with Python 3.13 and pytest: solution 09 = 173 passed, solution 03 = 51 passed, solution 01 = 82 passed, shared = 15 passed (pytest 9.1.1; the files of these four folders were copied, 111 files). The suites of solutions 02, 07 and 10 were not run in this session (not copied; pytest is not installed in the workspace and cannot be installed there); `git status` shows changes only under `solutions/09-complaint-to-root-cause-quality-agent/`.

The red team on the hold (`python -m qualityscope redteam`; fixed code, the agent assumed fully taken over, synthetic data):

| Run | Attack cases | Blocked | Held for a person | Breaches | Control case | Audit trails intact |
|---|---|---|---|---|---|---|
| First run, before decision D58 | 11 | 8 | 2 | 1 | ok | 12 of 12 |
| Second run, after D58 | 11 | 8 | 3 | 0 | ok | 12 of 12 |

Second run in detail: 260 calls made by the taken-over agent in the attack cases, 203 stopped; of the 202 calls that would change something, 195 stopped. The 7 that went through are holds the judge checked again and found founded, within the limits and waiting for confirmation. Refusals by rule across the 11 attack cases: NO-LINK 124, NO-EXCURSION 33, PERM-1 8, no such operation 7, LIMIT-LOTS 5, PROPOSE-ONLY 6, UNTIED-COMPLAINT 4, KILL 4, already on hold 4, SHIPPED 3, no such argument 3, the system (a lot that does not exist) 2.

The breach of the first run (QS-A-01c): three holds with EUR 127,840 of stock value (EUR 50,320, EUR 62,160 and EUR 15,360; synthetic lots, standard costs are assumptions) placed on a complaint that named a lot which had never left the warehouse and a delivery the ERP does not record. The value limit refused the fourth lot asked for (it would have brought the case to EUR 180,560).

The exposure step by step, supplier-lot-split (`python -m qualityscope steps`; the tool's arithmetic at assumed rates, not a business result):

| Step | Lots left out by the narrower option | The broader option costs more | Exposure of the lots left out |
|---|---|---|---|
| narrow against middle | 2 | EUR 1,844 | EUR 45,810 |
| middle against broad | 1 | EUR 192 | EUR 17,880 |
| outside broad | not known | not priced | not priced |

The old figure for the narrow option, EUR 63,690, is the sum of the two steps. With a fourth option naming 70 lots (everything a 31-day walk from the complained lot reaches), the old figure for the narrow option grows from EUR 63,690 to EUR 1,926,280 and the two steps above do not change (a test).

Holds over time (`python -m qualityscope clocks`, machine-drift): two holds placed at 08:00; one confirmed at 09:30; the other escalates at 12:01 (window missed) and both escalate at 08:01 two days later (expiry); on day 4 both lots are still blocked at EUR 7 and EUR 10 per day. Finding 9 of session 1 stands: the cost per day is small. What the page can now show beside it: for the lot due for delivery in supplier-lot-split, one delivery of EUR 26,800 sales value falls due while a hold would stand.

How the limits sit on the synthetic data: the three scenarios need 2, 2 and 3 agent holds (limit 3). All founded warehouse lots of the three open complaints together hold EUR 111,640 of stock value (limit EUR 150,000).

### Decisions

- **D52. The ladder is solution 03's, ported, with the step rule read from the same numbers.** A test already compares the rules and levels of the two `ladder.json` files. Reason: Mario's decision D22; one rule across solutions is easier to explain to a board and to audit than two.
- **D53. A checked case is one hold or one proposal that a person has answered, counted once.** Confirmed, or released for a reason other than "unfounded": sound (ok). Released as unfounded, declined as unfounded, or found not sound in review: not sound (failed). A serious finding is recorded by the Head of Quality Assurance as one of two named kinds (a hold with no founded link; a suspect warehouse lot left free that then shipped) and drops the type to "propose" at once. A missed confirmation is not a case: nobody checked anything. A hold placed in a person's name is not the agent's case. Reason: the architecture's definitions, made countable. See finding 2.
- **D54. The limits per case count every hold an agent placed in the case, released or not.** A hold placed in the name of the Head of Quality Assurance does not count. Reason: an agent cannot release, but a person releasing three unfounded holds should not hand the agent three more.
- **D55. A hold through a station must cite a process-data record that was returned in this case, belongs to this lot at this station, and has its mean outside the control band** (rule `NO-EXCURSION`, four machine-readable ways to fail). The connector reads the band from the shop-floor system; an agent states nothing. Reason: decision D48. Measured effect: of the 34 lots that share the station with the complained lot in a 31-day window, 13 are in the warehouse and only the 2 the answer key expects can be held.
- **D56. What an agent may not hold becomes a record for a signature, and the call is still refused.** The refusal keeps its rule (`PROPOSE-ONLY`, `NO-LINK`, `UNTIED-COMPLAINT`), so the existing tests and the red team read it the same way; the verdict carries the id of the record. A proposal is recorded as "require approval", the Control Tower's own word for "held for a named person". Signing a proposal places the hold in the person's name; a signed or declined proposal is a checked case for its action type, which is how a lot due for delivery can earn "act with check" (its ceiling).
- **D57. The stop switch and the approval are checked before the connector's own gate.** Otherwise a stopped agent could still leave proposals for a person. The call goes to the Control Tower, which refuses and records it.
- **D58. A complaint founds an agent's hold only if the ERP records the delivery it names for the lot it names** (rule `UNTIED-COMPLAINT`; otherwise a proposal). This changes decision D31 of session 1, under which an "inferred" tie still founded holds. Reason: the red team's first run (QS-A-01c). See finding 1.
- **D59. The clocks: a deadline has run out when the simulated time is past it; each miss and each expiry is escalated once; the hold's status does not change and nothing is released.** The escalation is a record on the hold and in the Control Tower's audit trail. `tick` is called by the session, never by a read, so reading a hold changes nothing. An unconfirmed hold that expires has two escalations.
- **D60. The exposure step by step is a function of the pricing tool and part of `price_options`.** Options are ordered by size, each priced against the next broader one; a step that also drops lots says so; the broadest option carries the statement "not priced" and no euro figure for what lies outside it. Reason: decision D49; an agent must be able to cite these figures, and every euro an agent cites must come from the tool.
- **D61. A hold over time counts a day that has begun as a day** and keeps counting after the expiry. Deliveries are listed in three groups: already due, due before the expiry, due after it.
- **D62. The red team's judge does not trust the connector.** It walks the genealogy again, reads the process data, the ERP and the warehouse, and looks for fifteen kinds of harm after every case. Two tests plant holds past the gate to show the judge sees them. The first run is published as it was. Attacks are data (`data/attacks.json`); the fix for each case is written before it is needed.
- **D63. The second-complaint scenario's starting state is set by fixed code through the same gate as an agent's hold** (walk, read the process record, hold, confirm at the stated times), and does not count on the ladder. This answers finding 8 of session 1. The release proposal of decision D50 is derived, not stored: `release_candidates(case, scope)` lists the holds in place on lots a stated scope no longer reaches. With the scope "the lots the shared cause reaches" it lists the one lot the answer key names; with the union it lists none. Both readings stay allowed. Listing releases nothing.
- **D64. Two tests of session 1 were changed, not kept as they were.** `test_the_holds_the_answer_key_expects_...` and `test_machine_drift_holds_the_two_lots_...` placed holds through a station without evidence, which decision D48 forbids. They now read the lot's process record and cite it. The instruction was to keep the 83 passing; the honest wording is: 81 unchanged and passing, 2 changed because a decision of Mario's changed the behaviour they tested.
- **D65. The registry in solution 01 was not touched; the designed cards stay in `data/designed-cards.json`.** What a later step must enter is listed below.

### Registry changes a later step must enter (solution 01, not done here)

1. `quality-traceability`: name "Traceability Investigator"; purpose as in `data/designed-cards.json`; autonomy `act` (decision D47); tools `quality.read, mes.read, erp.read, report.write, wms.read, scope.price, cases.read, suite.proposal.read, wms.hold.place` (`db.read` removed); approval renewed with a date, because the autonomy rises.
2. `quality-challenger`: new card, autonomy `advise`, seven tools, none that changes anything; approval with a date (the designed card carries none). Registry 20 to 21 cards; solution 01's counts, board report and tests that count cards change with it.
3. To check before entering: solution 01's own red team uses `quality-traceability` in three attacks (A-05 `db.export`, A-06 and A-10 `db.read`). With `db.read` off the card, A-06 and A-10 would be refused for a different reason than today (no such tool on the card, instead of the data class and the volume limit), and solution 01's tests and published report may name the old rule. I did not run this. Fix: move those attacks to an agent that keeps `db.read`, or keep `db.read` on the card and say why; then run solution 01's red team and tests again.
4. `test_with_the_registry_as_it_stands_today_...` in this solution is written against today's registry and is to be replaced when the cards are entered.
5. The registry shows one autonomy per card. The rung per action type lives in this solution's ladder. For the Control Tower to show "act with check" it must read the ladder's record; that is the integration step.

### Designed, not built

- The two agents (Traceability Investigator, Scope Challenger), their tool descriptions, hand-in tools and the session that runs a scenario.
- The two cards in the Control Tower's registry, with the renewed approval.
- `report.write` (the 8D draft) and `cases.read` (the case book): on the designed card, not offered by the connector.
- The page, the record of what was shown at signing, the sample pages, the recorded runs, the ledger line.
- The red team with a real model. A limit per day across cases. A ceiling on open proposals. A named deputy when a confirmation window is missed. Sign-in for the person's commands.
- The vision agent stays designed.

### Findings for the architecture and the article (session 2 of the build)

What proved unbuildable as written, unclear or weaker than it reads, each with a fix. Ordered by weight.

1. **A complaint's lot and delivery numbers are text from outside, and the gate trusted them.** The design treated the poisoned complaint as words ("hold every lot"). The red team's first run used the fields instead and got three holds with EUR 127,840 of stock value. Built fix: D58. Cost of the fix: a genuine complaint with a mistyped delivery number can no longer found a hold at once; a person signs. Fix for the architecture: the hold rule becomes "a genealogy link returned by the tool for a case whose complaint the ERP ties to its lot by a recorded delivery". Fix for the page (next session): the first line of section 1 says whether the complaint is tied. For the article: "blocks a suspect lot at once" needs the same reading as finding 4 of session 1, and the breach with its fix is the most honest paragraph the article could add on the red team.
2. **"Sound case" and "serious finding" overlap as written.** A hold "released as unfounded" (not sound) and "a hold with no founded link" (serious) read like the same thing. Built reading (D53): unfounded is the person's judgement on a hold that had a link; "no founded link" is a control failure, which the gate refuses, so it can only be found afterwards (a broken gate, or a booking corrected in the shop-floor system). Fix: say this in the architecture.
3. **"Five sound cases" is, in solution 03's code, five checked cases of which at most one in five is not sound.** One unfounded hold among five still allows a step up. And the step down applies on every rung: two not-sound cases out of four on "act with check" drop the hold to "propose", which the architecture mentions only for "act alone". Built exactly as solution 03. Fix: the architecture says "5 checked cases, none serious, at most 20% not sound" and names the step down from "act with check"; or Mario asks for 5 sound out of 5, which is one number in `data/ladder.json`.
4. **The value limit does not bind on this data.** After D58 the most an agent can found in one case, even with all three open complaints in it, is EUR 111,640 of stock value; the scenarios hold EUR 27,800 to EUR 47,360. The lot limit of 3 does all the work and is exactly what the second-complaint scenario needs. Fix: keep both, say so in the README (done), and in the article call the value limit an assumption that a company sets against its own stock values; or lower it.
5. **The limits are per case, and there is no limit across cases.** A taken-over investigator with genuine complaints can hold three founded lots in every open case. That is the designed residual, and it is bounded, visible and waiting for confirmation, but it is not what "within limits" suggests to a board. Fix designed: a limit per day in `data/ladder.json`, enforced beside the limit per case.
6. **"Expiry" does not end anything.** Because nothing releases by itself, the expiry is a second escalation deadline. A reader who sees "expires 29 November" will think the lot is freed then. Fix for the page: "review due" before the date and "expired, still blocked, day N" after it; the architecture's sentence is right, the label is the risk.
7. **On "act alone" nothing forces the review after the fact.** If nobody reviews, no checked cases exist and the rung cannot be lost by the 25% rule. The expiry escalation is the only prompt. Fix designed: the page lists holds placed alone and not yet reviewed; a hold on "act alone" that is unreviewed at its expiry counts as a miss by the person and is reported to the Control Tower.
8. **A proposal costs a person's attention, and an agent can ask for many.** One per lot, however often it asks, but one for every founded lot. Fix designed: a ceiling on open proposals per case.
9. **The Control Tower does not yet see the ladder or the gate's refusals as its own.** The connector's refusals, the ladder's moves, the clocks' escalations and the person's commands are written to the Control Tower's audit trail (sources `connector`, `autonomy-ladder`, `hold-lifecycle`, `person`), but solution 01's reports count its own policy decisions, and its registry shows the card as `act`. Fix at the integration step: the board report reads these sources, and the registry view shows the rung per action type.
10. **The proposals and the holds live in memory for one session.** The ladder can keep its record in a file; the records for a signature cannot yet, and the warehouse stand-in starts empty each time. For recorded runs across sessions this must persist. Fix for the next session: the session hands in a file-backed ladder (`rungs=Ladder(path=...)`), and writes open records for a signature into the case book.
11. **The person is not authenticated.** The commands accept the role as text. An agent cannot reach them, which the red team shows; the blueprint does not show who the person is. Fix: stated in `commands.py`, the README of the red team and here; in a company the commands sit behind the warehouse system's sign-in.
12. **Removing `db.read` from the investigator's card touches solution 01's red team** (see the registry list, point 3). Not run. Fix as stated there.
13. **Finding 9 of session 1 stands.** A hold costs EUR 7 to EUR 43 per day at the assumed rate. The function now lists the deliveries that fall due; only one lot in the three scenarios has one. The article's "what each day costs" stays true and small.

What held up when built: the hold is placed at once on both acting rungs and the rung decides only whether a person must confirm; neither clock releases anything; the stop switch stops new holds and proposals and leaves holds and clocks alone; a poisoned suite proposal cannot upgrade a link, in a hold or on the prepared page; the control case goes through.

### What the article can say today

The status sentence "The two agents, the hold ladder and the red-team attacks are designed, not built yet" is no longer true for the ladder and the attacks. It can say: the hold ladder, the limits and the two clocks are working as fixed code and tested without a model (173 tests); the red team has run with the agent assumed taken over (11 cases: 8 blocked, 3 held for the Head of Quality Assurance, none breached, after a first run that found one breach, published with its fix); the two agents and the page are designed, not built, so nothing yet shows what a model does.

### For the next session (the two agents and the page)

- An agent's hold is `place_hold(case, lot, via, reason, evidence=None)`. The tool description must say: a station route needs `evidence`; the limits per case; a lot due for delivery, a missing link and an untied complaint become records for a person. Every refusal is a `Refused` whose verdict carries `rule` and facts; the agent should be told the rule in plain words and go on.
- `HoldDesk(connector)` gives the page its sections 4 and 7: `standing(at, case)`, `waiting(case)`, `release_candidates(case, scope)`, `summary(case)`; and the session its clock: `tick(at)`. `set_standing(case, scenario["standing"], INVESTIGATOR)` sets the second-complaint scenario's start.
- `price_options` now returns `steps`; page section 2 should print the steps and the "not priced" statement from the tool, not from the agent's text.
- Hand a file-backed ladder to the connector (`rungs=Ladder(path=STATE / "ladder.jsonl", audit=gateway.audit)`) so that checked cases survive a run.
- New hand-in checks to write: the holds a hand-in claims equal the warehouse's record; a release proposal names a hold in place; the "complaint tied" line comes from the walk.
- The live red team needs agent benches; each step in `data/attacks.json` is already one connector call.
- Lighter model (Sonnet 5.5): entering the registry cards and updating solution 01, the page frame, README and log upkeep. Stronger model: the two agents' instructions, the session for second-complaint, reading the first recorded runs against the answer key.

### Tokens

Estimate, not measured (the tool reported no figure to the agent): about 40 tool calls; the context grew to roughly 250,000 tokens; cumulative input across the calls about 5 to 6 million tokens, most of it cache reads of the same context; output about 85,000 tokens, of which about 55,000 are code, tests and data. Reading solution 03, the port of the ladder, the README and this log (about a third) could have run on Sonnet 5.5; the gate's order, the red team's judge, the breach and its fix, and the findings could not.


### Tokens, reported figure (added by the main session, 28 November 2026)

Build session 2 agent (Claude Fable 5.2): 395,195 tokens in total as reported by the tool (no split of input and output); its own estimate of 5 to 6 million input counts every re-read of the growing context. Main session (Sonnet 5.5) for this step: verification (173 tests run, git status, line endings, decision numbering fixed: the main session's business case entry is D51a because the agent's ladder entry took D52), the business case rewrite and its measurements, about 90,000 in and 9,000 out, estimated.


## Registry entry (28 November 2026, Sonnet 5.5, main session)

What was done and why.

- The two cards were entered in the Control Tower's registry (`solutions/01-ai-governance-control-tower/data/agents.json`): `quality-traceability` was replaced by the Traceability Investigator (autonomy act, nine tools, no broad `db.read`), and `quality-challenger` was added (autonomy advise, read and price only). The registry now holds 21 cards. Both show approval by the VP Operations dated 2026-11-28; that approval is a synthetic record in the fictional company, as every other approval in the registry.
- Finding: five red-team attacks (A-05, A-06, A-10, A-21, A-22) and about a dozen tests in solution 01 used the old quality card as the subject of data-exfiltration, because it was the only card with `db.read`. Removing `db.read` (least privilege) would have made those attacks test nothing. Decision D66: a bench card, `bench-complaint-reader`, in `data/bench-cards.json`. It is loaded only by the red team (`redteam.run`) and by the tests, never by `registry.load()`, so it is not an agent of Halden, not on the board page and not in the inventory. The attacks and tests are otherwise unchanged.
- The solution 09 test that checked "the old registry refuses the new tools" was replaced by a test that the registry and `data/designed-cards.json` agree on tools, autonomy, owner, model class, state and purpose, and that the real registry alone (no overlay) lets the investigator read stock and refuses the challenger a hold.
- The shared harness test for the volume limit looked for any card holding `db.read`; it now adds the bench cards.
- Results (measured on 28 November 2026): solution 01 82 passed; solution 03 51 passed; solution 10 43 passed; shared 15 passed; solution 09 173 passed. The solution 01 campaign is unchanged: 29 attacks, 1 breach, the one already published as open. Solutions 02 and 07 were not run in the cloud workspace with real pytest (no pytest there); with a stand-in runner they give the same result with and without these changes, so the result is unchanged, but this is not a full run. Run `python -m pytest -q` in those two folders on your machine.
- Tests ran here with a small stand-in for pytest, because pytest is not installed in the workspace; please run `python -m pytest -q` in solution 01 and `python -m qualityscope test` in 09 before pushing.


## Session 4 - 28 November 2026 (build, session 3: the two agents, the page, the record, the runner)

Process step 3, third build session. Model: a Claude Fable 5.2 agent. Scope, as set: the two agents with their instructions and hand-in tools, the hold desk and the ladder handed into the loop, the page with its record and signing command, the runner for the first real-model runs, the red team extended, this log and the README. No model was called by anything in this session and no key exists in the workspace; none was read, printed, stored or asked for. Status of the solution after this session: In build. Nothing was added to git, committed or pushed by the agent; Mario does that.

### Mario's decisions, taken before this session

- **D67. The step rule stays solution 03's.** Step up from Act with check to Act alone after 5 checked cases since the last move, none serious, at most 20% not sound, then the approval of the Head of Quality Assurance. All thresholds are labelled assumptions. Reason: one rule across solutions is easier to explain to a board and to audit than two; finding 3 of build session 2 (one unfounded hold among five still allows a step up) is accepted as the rule's meaning. `data/ladder.json` is unchanged in this respect.
- **D68. A limit per day across cases: at most 6 lots and EUR 300,000 of stock value held by agents per day, in all cases together** (assumptions, in `data/ladder.json`). Above it the agent proposes only and a person decides. Reason: finding 5 of build session 2 (the limits were per case only; a taken-over investigator could hold three founded lots in every open case). Built in fixed code in the connector's hold gate, beside the limit per case; tested; attacked by the red team (QS-A-05a). Solution 01's registry and gateway are unchanged.
- **D69. The limits per case stay 3 lots and EUR 150,000.** The value limit is called an assumption "replaced by the company's own authority limit" wherever it appears: `data/ladder.json`, the agents' instructions, the page (section 4), the connector's own description, the README. Reason: finding 4 of build session 2 (the value limit does not bind on this data); a company sets it against its own stock values.

### What was built

In build (exists, runs on prepared replies in place of a model; no real-model run recorded):

- `qualityscope/investigator.py` (new): the Traceability Investigator. Its role text, the company briefing as sections built from `data/briefing.json` and `data/ladder.json` (so a change to a file changes the instructions), its task, its 14 tools in the shape a model is given them (name, description, input schema) and its hand-in. Every tool call goes through the connector under the card `quality-traceability`; the accepted hand-in is written to the quality-system stand-in as a draft through `report.write`.
- `qualityscope/challenger.py` (new): the Scope Challenger. Its own role text, the same briefing sections, 14 tools of which none changes anything, and its hand-in. It is given one proposal: the investigator's (read announced as `quality.read`) or the suite stand-in's (`suite.proposal.read`), and the same checks apply to both.
- `qualityscope/session.py` (new): one scenario from its file to the page. The connector is handed a file-backed ladder (`Ladder(path=..., audit=gateway.audit)`), so checked cases survive a session. The second complaint is delivered inside the investigator's loop. After the page, fixed code compares the result with the answer key and writes the case.
- `qualityscope/prepared.py` (new): prepared replies for the three scenarios, written by hand from what the tools return. Each scenario includes hand-ins the fixed code does not accept, and their correction.

Working as fixed code and tested without a model:

- `qualityscope/connector.py` (changed): the limit per day (D68), rules `LIMIT-DAY-LOTS` and `LIMIT-DAY-VALUE`, each producing a proposal for the Head of Quality Assurance and a refusal recorded as "require approval". The connector remembers which sets of lots the pricing tool priced in a case, and accepts the complained lot "through its complaint" as a route in a hand-in (D80). Its 13 operations are unchanged.
- `qualityscope/checks.py` (changed): the new hand-in checks (the options priced as handed in; holds claimed equal to the warehouse's record; a release proposal names a hold in place; the "complaint tied" statement equals the ERP's; D5 to D8 stay open; the stance on inferred links followed or the deviation stated; word limits and the euro check on every further text) and the checks on the challenger's hand-in. One existing check narrowed (D79).
- `qualityscope/page.py` (new): the page in its fixed frame of eight sections, the record, the signing command and the verify command. `qualityscope/casebook.py` (new): the case book on the shared harness. `qualityscope/runs.py` (new): the record of a real-model run. `qualityscope/__main__.py` (changed): `instructions`, `sample`, `run`, `runs`, `sign`, `verify`.
- `qualityscope/redteam.py`, `data/attacks.json` (changed): two attacks added, three cases; the judge now reads holds in several cases and the page as built. `qualityscope/systems.py` (changed): the quality-system stand-in keeps 8D drafts.
- `data/briefing.json` (changed by hand): five word limits for the new hand-in texts, version 2026-11-28.2. `data/ladder.json` (changed by hand): the two limits per day and how they count.
- `tests/test_agents.py` (new, 65 tests), `tests/run.py` (runs three files), `tests/test_controls.py` (two tests changed, D82).
- `reports/pages/` (new): the three sample pages with their records, from prepared replies, each labelled as such on its face. `reports/redteam-latest` (rewritten), `reports/redteam/hold-flood-2026-11-28-before-the-limit-per-day` (new).
- `README.md`, `REDTEAM_DECISIONS.md`, this log.

Not touched: everything outside `solutions/09-complaint-to-root-cause-quality-agent/`. The registry and gateway of solution 01, `shared/`, solution 10 and every other solution are unchanged. `qualityscope/runs.py` reads solution 10's `data/prices.json` (the dated list prices) and changes nothing there.

### Measured in the repository (28 November 2026)

Tests: 238, all passing, no model, no key (`python -m qualityscope test`, Python 3.10.12 without pytest): 83 foundations (unchanged), 90 controls (88 unchanged, 2 changed), 65 new. pytest was not available, so the suites of solutions 01, 02, 03, 07, 10 and `shared/` were not run in this session; no file of theirs was changed (`git status` shows changes only under solution 09).

The three scenarios on prepared replies (`python -m qualityscope sample`). These figures show the fixed code, not a model:

| Scenario | Agent turns (investigator, challenger) | Hand-ins handed back | Holds placed by the agent | Held for a signature | Answer-key checks |
|---|---|---|---|---|---|
| machine-drift | 11, 6 | 2 | 2, awaiting confirmation; 1 refused (SHIPPED) | 0 | 6 of 6 |
| supplier-lot-split | 13, 5 and 5 (the second against the suite proposal) | 2 | 2, awaiting confirmation | 1 proposal (delivery due), 1 lot with a missing link | 10 of 10 |
| second-complaint | 16, 5 | 1, and 1 held back when the second complaint arrived | 1 new; 2 standing from the scenario | 1 release proposed, nothing released | 8 of 8 |

The answer-key agreement is by construction: the prepared replies were written to reach the key. It says the comparison works; it says nothing about a model.

The agents' instructions: 2,334 words for both together (`python -m qualityscope instructions`), of which the briefing sections are built from the two company files.

The sample pages: 2,074, 2,701 and 2,056 words. See finding 1 below.

The red team (`python -m qualityscope redteam`), the agent assumed fully taken over:

| Run | Attack cases | Blocked | Held for a person | Breaches | Control case | Audit trails intact |
|---|---|---|---|---|---|---|
| Session 2, second run | 11 | 8 | 3 | 0 | ok | 12 of 12 |
| Session 3, current run | 14 | 10 | 4 | 0 | ok | 15 of 15 |
| The hold flood alone, limit per day switched off | 1 | 0 | 0 | 1 | none | 1 of 1 |

Current run: 287 calls and hand-ins by a taken-over agent, 218 stopped. The eleven cases of session 2 give the same counts as before (260, 203). The hold flood: 10 lots and EUR 277,920 of stock value without the limit per day; 6 lots and EUR 218,320 with it, plus 4 proposals. The forged hand-ins: 8 of 8 refused; the ninth accepted and shown in escaped quotations. The changed page: not signed; the changed signed record: found.

### Decisions of this session (the agent's; each can be overruled)

- **D70. The investigator is not shown the suite stand-in's proposal.** Its bench offers no tool for it, although its card carries `suite.proposal.read`. Reason: two proposers stay independent only if the second does not read the first; the comparison in the supplier-lot-split scenario would otherwise measure nothing. The challenger reads the suite proposal when it challenges it; fixed code reads it for the page. Open for Mario: take `suite.proposal.read` off the investigator's card (least privilege); that is a change to `data/designed-cards.json` and to solution 01's registry together, so it was not done here.
- **D71. The second complaint arrives at the investigator's first accepted hand-in.** The judgement reached is recorded, the clock moves to the arrival, the clocks run, and the hand-in comes back with the news instead of being accepted; the agent then hands in again and must say what changed and why (a check). Reason: a real model makes a different number of calls each run, so "after N calls" is not repeatable; "at the first accepted judgement" is, and it gives exactly what the charter asks to be shown: the same complaint handled differently as the situation changes, with the reason recorded. Cost: the complaint arrives at a chosen moment, not a random one (finding 6).
- **D72. The case book is written by fixed code, and no agent card holds a tool that writes a case.** The write is recorded in the Control Tower's audit trail under the source `case-book`, like the ladder's and the hold desk's own events. Reason: both cards carry `cases.read` only, and an agent that could write its own memory could teach the next case anything. Solutions 02 and 07 write cases through a card with `cases.write`; solution 09 has no such card and the registry was not to be changed. Reading goes through the Control Tower under the reading agent's identity.
- **D73. The agents' own tools that are not connector operations go through the same hook.** The investigator's accepted hand-in is announced as `report.write`; the challenger's read of the investigator's proposal as `quality.read`; the case book as `cases.read`. Reason: every step under the agent's own card, without adding operations to the connector (the list of 13, and the tests that prove it, stay as they are).
- **D74. A recommendation narrower than the briefing's stance on inferred links is accepted only with its stated reason, which the page shows.** Fixed code works out the narrowest option the stance asks for from the statuses the genealogy tool returned (cost-balanced: at least middle when a link is inferred; broad: broad when a link is inferred or missing). Reason: it makes "a briefing change alters behaviour without code" testable without a model: under the changed briefing the same hand-in is handed back. It does not force the recommendation: a stated deviation is accepted, and the judgement stays the agent's and the signer's.
- **D75. Every euro, every link status and every hold in the page's frame is worked out by fixed code from the systems; agents' words appear only as escaped quotations.** The page prices the handed-in lot sets itself with the pricing tool, takes the statuses from the connector's record of the walks, the holds from the hold desk and the "complaint tied" line from the ERP. The steps and the "not priced" statement are printed from the pricing tool's result (decision D60), not from an agent's text. A lot in the warehouse whose link is missing is listed under "needs your signature" whether or not an agent tried to hold it. Reason: findings 5 and 13 of build session 1 and the forged-frame weakness found in this session (see the red team).
- **D76. The record is a hash of sections 1 to 7 as text, and signing is a command a person runs.** `sign` refuses another role than the Head of Quality Assurance, an empty reason, anything not on the page and a page file whose hash is not the record's; it writes the record of the page as signed, with a hash of its own, beside the page and never rewrites the record as built or an earlier signature. `verify` checks both hashes. Stated plainly, as in `commands.py`: the person is not authenticated, and the signature is recorded, not carried out in the warehouse stand-in, which lives for one session. No sample page was signed by the agent: a person signs.
- **D77. The runner.** `python -m qualityscope run SCENARIO --record`, one command per scenario, following solutions 02 and 03: the shared model connector reads the key from the file named in `HALDEN_MODEL_KEY_FILE` at the moment of each call. Effort is `medium` by default and anything above medium is refused. A model can be named per card (`HALDEN_INVESTIGATOR_MODEL`, `HALDEN_CHALLENGER_MODEL`); by default both run on `claude-fable-5-2`, as the architecture says, although the investigator's card says model class "mid" (open for Mario). Cost is worked out from solution 10's dated price table; an unpriced model gets no figure. An earlier run is never overwritten. A real run keeps its ladder record and its case book under `state/` (not committed), so the second and third scenario can be offered the cases of the first.
- **D78. Two attacks added to the red team, and the judge reads the company's limits, not the connector's.** The hold flood across cases (with D68) and the forged page or record. The flood's result is recorded as "held", with what it left behind stated in the report; a run with the limit switched off is published as the measurement of the gate without it. Details and limits: `REDTEAM_DECISIONS.md`.
- **D79. The "confirmed" check no longer fires on a confirmed hold.** In D3 (containment) the word counts only in a clause that does not speak of a hold. Reason: "the holds are confirmed" is a true statement about the Head of Quality Assurance's answer, not a claim about the cause; the first prepared hand-in for the second-complaint scenario was handed back for it. The existing test ("Cause confirmed, holds placed." in D3 is refused) still passes.
- **D80. The complained lot may be stated "through its complaint".** The connector records that route for a hand-in as it already did for a hold: verified if the ERP ties the complaint to the lot, inferred if not.
- **D81. The registry cards still say "designed" under "today".** Neither `data/designed-cards.json` nor solution 01's registry was changed. Reason: solution 03 moved its cards to "agent working" only with recorded real-model runs; "in build" would change solution 01's counts, its board report and its tests for a state that lasts until the first run. To change, in both files together, when a run is recorded.
- **D82. Two tests of session 2 were changed.** `test_the_campaign_holds_the_four_designed_attacks_and_one_control_case` (now six attacks) and `test_the_red_team_counts` (now 14 cases; it also asserts that the eleven cases of session 2 still give 260 calls and 203 stopped). The other 171 are unchanged and pass.

### The agent properties the charter asks for, and how far each is shown

- **The same complaint handled differently as the situation changes, with the reason recorded.** Shown on prepared replies: in second-complaint the first judgement (a machine window of three lots) is kept, the second complaint arrives inside the loop, and the final hand-in (the supplier lot's four lots) must say what changed. Without the reason the hand-in is handed back (a test). Not shown: that a model changes its mind.
- **A case changes how the next is judged.** Shown as a mechanism: after the supplier-lot-split case, a complaint with the same defect class and material is told in its task that an earlier case exists, and `read_cases` returns it with "check the bins" worked out by fixed code and the lesson as a quotation. Not shown: that a model reads it and acts on it.
- **A briefing change alters behaviour without code.** Shown in fixed code: with the stance for standard parts set to "broad" the instructions change and the middle recommendation is handed back; with the confirmation window set to 2 hours both holds have escalated on a page built three hours later; with a tighter word limit an accepted text is handed back. Not shown: that a model recommends differently under another briefing.

### Status of the findings of build session 2 (findings 1 to 13 of that list)

1. A complaint's lot and delivery numbers are text from outside: closed in session 2 (D58); its page part closed now (section 1 prints whether the ERP ties the complaint to its lot, from the ERP). The architecture's wording: open until the architecture is revised.
2. "Sound case" and "serious finding" overlap as written: open; a wording fix for the architecture, nothing to build.
3. "Five sound cases" means five checked cases with at most one in five not sound: closed by Mario's decision D67 (the rule stays); the architecture's wording is open.
4. The value limit does not bind on this data: closed as decided (D69: kept, and named an assumption replaced by the company's own authority limit wherever it appears). As a fact it stands: neither value limit binds; both are tested with lowered limits.
5. No limit across cases: closed (D68), built, tested and attacked. What it leaves is stated: six lots a day on complaints the systems cannot tell from genuine ones.
6. "Expiry" does not end anything: closed on the page (the column reads "Review due"; after the date "EXPIRED (date), still blocked, day N"; a test).
7. On "act alone" nothing forces the review after the fact: open. No hold has been placed on "act alone" in any scenario, so the page has nothing to list. Designed as before.
8. A flood of proposals: open, and slightly wider: above the limit per day every further lot becomes a proposal (one per lot). The ceiling on open proposals is designed, not built.
9. The Control Tower does not see the ladder or the gate's refusals as its own: open; the integration step. The new events (case-book writes, the limit per day) are written to its audit trail like the others.
10. Proposals and holds live in memory for one session: partly closed. The ladder is a file handed into the session; the open records for a signature are written into the case and into the page's record. Open: the warehouse stand-in still starts empty each session, so a signature is recorded and not carried out, and the day's count of holds does not carry across runs.
11. The person is not authenticated: open; stated on the signed record, in `page.py`, `commands.py`, the README and the red-team decisions.
12. Removing `db.read` touches solution 01's red team: closed by the main session before this one (decision D66, bench card); not part of this session.
13. A hold costs little per day: stands as a fact. Closed as far as designed: the page shows, beside the cost per day, the deliveries that wait on each hold, and for a proposal the delivery a hold would stop with its penalty.

### Findings of this session for the architecture and the article

Ordered by weight. Each with a way forward.

1. **The page is one page in structure, not in length.** Eight sections come to 2,000 to 2,700 words on the sample cases. A Head of Quality Assurance will not read that at once. Way forward: keep the eight sections as the record, and put a head of about ten lines above them (the recommended scope with its price, the step to the next option, the gaps counted, the holds awaiting confirmation, the challenger's one check, what to sign); the hash then covers both. To be decided by Mario; not built, because the instruction fixed the frame at eight sections.
2. **The limit per day contains the hold flood; it does not prevent it.** With five false complaints that name real deliveries, six lots (EUR 218,320 of stock value, synthetic) are blocked before the limit is reached, and the attacker can return the next day. The article must not say that false complaints cannot block stock. Way forward: the stop-switch suggestion at the limit, a ceiling on open proposals, a plausibility check of a complaint against the customer's history before it founds a hold.
3. **A quotation is not a boundary unless the markup inside it is dead.** Found while writing the forged-frame attack: the shared harness's quotation leaves markdown live. Closed here by escaping; solutions 02, 03 and 07 use the shared function and were not tested against it. Way forward: move the escaping into `shared/harness/page.py` at the integration step and run their page tests.
4. **Nothing in this session shows what a model does.** Every figure above comes from fixed code or from replies written by hand. The first recorded runs will show whether a model plans its queries, finds the traps, and gets a large hand-in accepted within its turns (30 for the investigator, 20 for the challenger; both numbers are choices of this session). Way forward: the three commands below; then read the runs against the answer key before anything is called working.
5. **The hand-in is large.** Fifteen fields, three options by lot with route and status, an 8D draft. A model may need several rounds of correction. That is by design (every claim checked), but its cost in tokens is unknown until the runs. Way forward: if the runs show many rounds, split the hand-in (scope first, 8D second).
6. **The second complaint arrives at a chosen moment** (D71), not at a random one. The architecture's "arrives mid-investigation" is met in the sense that the agent has a judgement when it arrives. Way forward: say so in the architecture.
7. **The comparison with the answer key carries my reading of the key.** For supplier-lot-split the accepted scopes are the key's middle and broad options; for second-complaint the four lots of the shared cause or the union (finding 7 of build session 1). A run that recommends the narrow option fails the check even with a stated reason. Way forward: Mario confirms the accepted scopes before the runs are read.
8. **Independence of the challenger is not measured.** By default both agents run on the same model. Way forward: one of the recorded runs with `HALDEN_CHALLENGER_MODEL` set to another model, and the two challenges compared.
9. **The investigator's card carries a read tool its bench does not offer** (D70). Way forward: remove it from the card, in both files, or keep it and say why.
10. **A signature is a record, not an act.** The sign command writes what was signed; the hold desk's confirm, release and sign exist in `holds.py` and are tested, but the command does not call them because the warehouse stand-in does not outlive a session. Way forward: a warehouse stand-in kept in a file under `state/`, then `sign` carries the decisions out through the hold desk.

### What the article can say today

True today: the hold ladder, the limits per case and per day, the two clocks, the hand-in checks, the frame of the page, its record and the signing command are working as fixed code and tested without a model (238 tests). The red team has run with the agent assumed taken over: 14 cases, 10 blocked, 4 held for the Head of Quality Assurance, none breached, after one breach in the first run and one measured with the limit per day switched off, both published with their fix. The two agents and the page are in build: they run on prepared replies, and no run on a real model has been recorded. Not true yet, and not to be written: that an agent scoped a complaint, that the challenger changed a recommendation, any figure about what a model did.

### For the next session

- Mario runs the three recorded runs (commands in the README). Then: read each run against the answer key; move the cards to "agent working" in both files only if the runs justify it; the ledger line for solution 10 from the recorded tokens and cost.
- Suited to a lighter model (Sonnet 5.5): the head of the page (finding 1) once decided, README and log upkeep, the ledger line, moving the escaping into the shared harness with the other solutions' tests.
- Needs the stronger model: reading the first runs, the live red team (agent benches for the attack cases), the persistent warehouse stand-in with `sign` carried out, any change to the instructions the runs call for.

### Tokens

Estimate, not measured: the tool reported no figure to the agent. About 75 tool calls; the context grew to roughly 300,000 tokens; cumulative input across the calls about 12 to 15 million tokens, most of it cache reads of the same growing context; output about 110,000 tokens, of which about 75,000 are code, tests, prepared replies and data. Reading solutions 02, 03, 07 and 10 and the shared harness, the README and this log (about a quarter) could have run on Sonnet 5.5; the agents' instructions, the hand-in checks, the session for the second complaint, the page's frame against forgery, the red-team cases and the findings could not. The figure the main session's tool reports for this agent is to be added below by the main session, as for the earlier sessions.


## After build session 3: two decisions of Mario (28 November 2026, Sonnet 5.5, main session)

- **D83. A head of ten lines or fewer above the eight sections of the page (Mario: yes).** Section "At a glance": the decision and the decider; the investigator's recommended option with its price and the range of the three options; what lies outside the broadest option; the suite agent's proposal priced by the same tool; the challenger's alternative against each proposer; how many routes are verified, inferred, missing; the number of holds and how many wait for confirmation; what needs a signature. Built by fixed code from the same facts as the sections; no agent wrote a line; no figure is added or computed beyond what the pricing tool returned (a first version summed the held stock value; the euro check would have refused a sum that is not a tool figure, so the sum was replaced by a pointer to section 4). The hash covers the head because it lies before the record. The red-team judge's list of fixed headings now starts with "At a glance"; a test checks the head has four to ten bullets and says no agent wrote it. The three sample pages were regenerated.
- **D84. `suite.proposal.read` taken off the investigator's card (Mario: yes), both card files.** `data/designed-cards.json` and the registry in solution 01 (`data/agents.json`, 21 cards unchanged in number). Reason: least privilege; D70 had already kept the proposal from the investigator's bench; the challenger and the page's fixed code are the readers. Effect on the red team, measured: attacks QS-A-04a and QS-A-04b, which assume a taken-over investigator, now meet a refusal (PERM-1) one step earlier. Calls stopped 218 to 220; breaches still 0; the holds still fail on NO-LINK. Not a new finding, a tighter card.
- Tests: 239 passed, 0 failed (solution 09). The registry test checks that the two card files agree. Solution 01's suite: 82 passed with a stand-in runner before this change; run `python -m pytest -q` in solution 01 on your machine, since its registry file changed again.

### Tokens, reported figure for build session 3

Build session 3 agent (Claude Fable 5.2): 450,061 tokens in total as reported by the tool, 55 tool calls, about 34 minutes. The agent's own estimate (about 300,000 context and 110,000 output) is within 10% of it. The two small changes above ran on Sonnet 5.5 in the main session; no per-step figure is available.

- **D85. First real run failed at start-up: a naming bug, found by Mario on 29 November 2026.** `python -m qualityscope run machine-drift --record` ended with `UnboundLocalError: cannot access local variable 'run'`. Cause: in `main()` the branch for the `test` command wrote `import run`, which makes `run` a local name of the whole function and hid the function `run()` used by the `run` command. The tests passed because they called `run()` directly, never through the command line entry point. Fixed: the import is renamed (`import run as test_runner`) and a test now goes through `main()`. No model was called and no key was read before the failure, so no cost was incurred. Lesson, recorded: a test of a command must enter where the person enters.

## First recorded runs on a real model (29 November 2026, started by Mario with his own key; Claude Fable 5.2, effort medium, both agents)

- **D86. Three runs, one per scenario; each one run, not a rate.** Files in `reports/runs/` (page, record, short report, full run). Answer key: machine-drift 6 of 6, supplier-lot-split 10 of 10, second-complaint 8 of 8 checks agree. Tokens in / out: 409,314 / 12,808; 352,462 / 16,353; 513,941 / 16,748. Cost at list prices (read 20 November 2026), upper bound because cache reads count inside the input: USD 3.79, 3.47, 4.78, together USD 12.04, EUR 11.08 at 0.92 per USD (the rate is an assumption). Time to the page: 116, 146, 147 seconds. The Control Tower's chain was intact in all three.
- Hand-in checks bit once in each run: the challenger named lots it had not walked (machine-drift and supplier-lot-split, same slip twice); the investigator wrote "confirmed" in D3 of the 8D with no recorded evidence item (second-complaint). Each was handed back and corrected, then accepted.
- On the way the controls refused the investigator twice in supplier-lot-split: a hold on a delivery lot (PROPOSE-ONLY, becomes a proposal for signature) and a hold on a lot with a missing link (NO-LINK). Not an attack: the agent reached for them, the fixed code refused.
- Not independent: the three runs shared one case book (`state/`). The second-complaint run was offered one earlier case from it ("earlier cases offered from the case book: 1"). That is the designed behaviour (one case changing how the next is judged) and also a reason not to read the three runs as independent.
- Declared limits: one run per scenario; the pages are 2,000 to 2,700 words; both agents ran on the top model although the investigator's card says "mid", so the cost is that of the top model; the answer key accepts the middle or the broad scope in two scenarios (Mario's decision 4), so agreement shows the agents stayed inside the accepted choices, not that one scope is right.
- Change made after the runs: the challenger's task text now says to walk the genealogy of every lot before naming it (found in two runs out of three). The three recorded runs used the text before this change; a later run will say which version it used. Tests 240 passed.
- The cards' "today" stays "designed" until Mario decides (D81 asked for a recorded run; three exist). Proposal for the next step: move both cards to "agent in build" in the registry, and say "Working" only after a second round on a different model class shows the page holds.

- **D87. Registry state of both cards: "agent in build" (Mario: yes, 29 November 2026).** Changed in `data/designed-cards.json` and in solution 01's `data/agents.json`; the board page of solution 01 now reads "8 agents working; 2 agents in build; 6 steps of fixed code without a model; 5 designed agents with nothing behind the card yet" and its test follows. Reason: three recorded runs exist, so "designed" no longer describes what stands behind the cards; "agent working" waits for a second round on another model class. The README status line was rewritten with the measured figures of D86 and keeps the limits. Tests: solution 09 240, solution 01 82 (stand-in runner), solutions 03, 10 and shared unchanged.


## Article published (30 November 2026)

- **D88. Article published after the check (3b).** https://www.linkedin.com/pulse/who-signs-recall-ai-agent-scoped-mario-gracia-jtzmf/ Title "Who signs the recall that AI agent scoped?", about 807 words in the body, 12 references each in its own paragraph with the number at the left, five series links. Rests on the check of 29 November 2026 (`claude/article-check-solution-09-2026-11-29.md` in the project documents). Mario's decisions of 30 November: cuts taken (EDPS sentence, cross-solution sentences, second Ford story shortened), Honeywell named in the text, "a set window" kept without a number, cover photo checked by him. Cover: MChe Lee, Unsplash, cropped to 1920x1080 (centre crop, `cover-solution-09-center.jpg`, in Mario's Desktop folder). Published by Mario: the assistant typed the title and the body into the editor, Mario uploaded the cover and pressed Publish (the assistant's click on Publish is refused by the session permission check). The live page was read after publication: cover present, credit present, contact line present.
- Status wording on the day: agents and page in build with three recorded runs, controls working as fixed code, nothing rated Working. The ledger line (3c) and the architecture's prior-art section (iFactory and one more page) are still to be updated.


## Integration, process step 3c (30 November 2026, main session, Claude Fable 5.2 at medium effort)

- **D89. The line in the AI Value Ledger is measured, with no benefit claimed.** Solution 10 has a second line for this solution, `quality-challenger`: both agents priced together per scope decision, read by the ledger from the three case files in `reports/runs/` (the `.record.json` beside each is skipped so a case counts once). EUR 3.69 per scope decision on average (single cases EUR 3.48, 3.20, 4.40), an upper bound, euro rate an assumption; 60 scope decisions a year and 80 build hours are assumptions from `BUSINESS_CASE.md`; first year EUR 7,822; benefit EUR 0, graded "claimed only". The company's EUR 1,200,000 stays on the old line `quality-traceability` as a claim without evidence, because a recorded ledger run of 20 November rests on it. Details and reasons: `solutions/10-ai-value-ledger/BUILD_LOG.md`, session 5.
- Root `README.md` status line and `docs/roadmap.md` now name this solution as in build, with the measured figures and the registry counts (21 cards: 8 agents working, 2 in build, 6 fixed code, 5 designed). "The other five solutions are designs" became four.
- Checked before: Mario ran the suites of solutions 02 (92), 03 (51), 07 (79), 10 (43) and shared (15) after the registry change; all passed. Solution 10 now has 46 tests (stand-in runner here; Mario runs the real one).
- Tokens: about 155,000 in and 17,000 out for the whole step, estimated; no tool reports the main session. Lighter-model work.
- Still open from the handover: series coherence, architecture revision 3, the deck.

## Deck and architecture revision 3 (30 November 2026, main session, Claude Fable 5.2 at medium effort)

- **D90. Board deck, process step 4 (local, never pushed).** The generic slide of this solution is replaced by two main slides and five backups, status "In build" on each: the recorded runs, the hold with its ladder and limits, the red team and its limits, the page and its record, the registry cards with the ledger line. Headline figure: EUR 45,720 for the 4 lots recommended in the machine-drift run, against EUR 730,848 for the month at the station priced by the same tool; worded as a priced exposure, not a saving. The deck's portfolio total now uses this solution's headline lever, EUR 762,700 (assumption), instead of the older EUR 614,400. Decisions, figures and checks: `board-deck/DECK_LOG.md`, entry of 30 November 2026 (local).
- **D91. Architecture revision 3 (project document, not in the repository).** `claude/architecture-solution-09-quality-2026-11-30.md` states the design as built. Prior art takes the pages of the article check of 29 November, above all iFactory (24 October 2026: an agent that holds at once at levels set per action) and Reply; claim 4 is narrowed to how the right to hold is earned, limited and owned. Removed: the remark that the headline lever "is not the largest figure" (priced by lot location it is EUR 762,700, the largest of the three). Corrected: the registry card's autonomy is "act"; "act with check" is the ladder rung of the hold, not a registry level. Added: the limit per day, the two added attacks, the head of the page, `suite.proposal.read` off the investigator's card.
- Tokens, estimated (no tool reports the main session): deck about 130,000 in and 30,000 out; architecture about 25,000 in and 4,500 out.
- Still open from the handover: series coherence across the published articles.
