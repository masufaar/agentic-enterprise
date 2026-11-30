# AI Value Ledger

**Status: working as a blueprint. The ledger is fixed code and the analyst agent runs on a real model, on synthetic data, with three recorded runs (20 November 2026); not connected to real systems.** Each scenario has run once, so these are observations, not rates. The cost of three lines is not synthetic: it is read from the real run records of [solution 02](../02-ot-it-convergence-sentinel/), [solution 07](../07-self-healing-service-desk/) and, since 25 November 2026, [solution 03](../03-supply-chain-disruption-war-room/) in this repository. Still designed: the ledger reading its own review runs, and more than one measurement record in the portfolio.

One line per AI agent: what it cost, what it returned, and how good the evidence behind that number is.

Background article: [Who checks what that AI agent earned?](https://www.linkedin.com/pulse/who-checks-what-ai-agent-earned-mario-gracia-kso3f/)

## The management issue

In April 2026, Uber's chief technology officer told The Information that the company's AI budget for the whole year was gone; it had lasted four months. Nothing had failed: engineers used the tools far more than planned. A month later, asked whether that spending showed up in better products, Uber's president said the link was not there yet. By August the company had brought its cost per token down. The cost problem was solved in four months. The value question stayed open.

That is the shape of the problem everywhere. The cost side is exact, because the invoice arrives. The benefit side is written by the people who asked for the budget.

## The gap

Tools that attribute AI cost are now ordinary: they tag tokens and charge them back. Value dashboards inside agent platforms exist too, and the ones read on 20 November 2026 take the number of runs and multiply it by a saving the agent's author entered. That is a claim with arithmetic around it, not a result.

What is missing is the part a finance director would insist on for a machine on the plant floor: where was the benefit measured, by whom, over what period, and what happens to the figure when nobody measured anything.

## What it is

- **The ledger.** Fixed code. It reads the run records of the other solutions in this repository, prices them from a dated price table, reads each benefit claim and grades the evidence behind it. Arithmetic belongs to code.
- **The grade, worked out by code, never typed in.** `measured` when the claim names a measurement record that exists; `calculated` when it has a formula and written-down assumptions, which the ledger recomputes; `claimed` when it has neither. Totals are held apart by grade and never added across grades.
- **The analyst agent.** One agent, a language model in a loop inside the [shared harness](../../shared/). It challenges each claim as an auditor would, names the proof that is missing, gives every agent a verdict and writes the page. It decides nothing and changes no budget.
- **The page for the Chief AI Officer**, who decides with the CFO.

## The controls around the agent

In fixed code, where no agent can talk its way round them.

| Control | What it does |
|---|---|
| The Control Tower | Every tool call goes through the gateway under the identity `value-ledger`, and is recorded |
| Advice only | The review refuses to run at all if the registry card ever gives this agent anything but `advise` |
| No funding on a claim | An agent whose benefit is only claimed cannot be recommended for funding, however large the claim |
| No funding at a loss | An agent that costs more than it returns on the ledger's own figures cannot be recommended for funding |
| Every agent judged | Every agent in the ledger needs a verdict; no agent outside it may be given one |
| Cost that outruns use | An agent whose cost per use grows faster than its use must be named to the board, in the board text itself |
| Only the ledger's figures | Every euro figure in the agent's text must be one a tool returned |
| Word limits | Every text stays within the limit the company briefing sets |

## What the ledger shows today

Run `python -m ledger ledger pays-back`:

| Agent | First-year cost | Benefit | Evidence |
|---|---|---|---|
| Service desk resolution agent, with its verifier (solution 07) | EUR 35,157 (**measured**) | EUR 611,000 | measured: tickets closed without a person, 13 weeks against the 13 weeks before |
| Portfolio truth agent | EUR 11,521 (assumed) | EUR 180,000 | calculated: 2,000 hours x EUR 90 |
| Sentinel planner (solution 02) | EUR 15,287 (**measured**) | EUR 800,000 | calculated: 2 plant-days x EUR 400,000 |

The three benefits are never added together. On this blueprint, almost every benefit is graded `calculated` or `claimed`, and that is the point: the ledger shows a board exactly where the evidence is thin and what to measure first.

### The two real figures

The Sentinel line's cost is not an assumption. The ledger reads the five recorded runs in `solutions/02-ot-it-convergence-sentinel/reports/runs/`: 332,008 tokens in and 32,012 out on Claude Fable 5.2, which at the list prices of 20 November 2026 is USD 3.94, EUR 3.62 at the stated rate, EUR 0.72 a run. It is an upper bound: the model connector counts cache reads inside the input total, and cache reads cost less. The ledger says so on the line and on the page.

Against it stands EUR 800,000 a year of claimed benefit, which is an assumption from the business case. Cost measured, benefit assumed: that is the honest state of this repository, and the ledger is built to show it rather than hide it.

The service desk line's cost is measured too, since 23 November 2026, and in a different unit: **per verified resolution, not per closed ticket.** One verified resolution is one run of the resolution agent and one check of the closure by the verifier, which cannot close a ticket. The ledger reads the 19 agent runs inside the four scenario records in `solutions/07-self-healing-service-desk/reports/runs/`, on Claude Fable 5.2 at medium effort:

| Agent | Runs | Average tokens in / out | EUR per run |
|---|---|---|---|
| Resolution agent | 8 | 25,630 / 1,376 | 0.24 |
| Verifier | 11 | 5,779 / 764 | 0.07 |
| **One verified resolution** | | 31,410 / 2,140 | **0.31** |

At 46,000 tickets a year (assumption) that is EUR 14,257 of model cost, of which checking every closure is about EUR 3,250. Build effort, 220 hours at EUR 95 (assumption), brings the first year to EUR 35,157. Three things to read with it:

- It is an upper bound: cache reads are counted at the full input price.
- It is measured on the model this repository tests with, one of the most expensive on the price table. The portfolio's earlier assumption was a small model at a tenth of a cent a run; a company chooses its model, and the ledger prices whatever it records.
- Every closure is checked because every ticket type starts the autonomy ladder at "act with check". A type that earns "act alone" is checked on a 20% sample, and the unit gets cheaper. The share is data in the portfolio file, not code.

The red-team records of solution 07 are kept in `reports/redteam/` and are not read: an attack is not a unit of work.

The war room has a measured line as well, since 25 November 2026, and solution 03 now has **two lines on purpose**. `disruption-monitor` is unchanged: the fictional company's claim about a monitor it says it runs, with an assumed cost that grows faster than its use and a calculated benefit of EUR 240,000. `sourcing-options` is what this repository has actually built and run: the disruption monitor and the sourcing options agent, priced together **per feed signal**. The monitor runs on every signal; the sourcing agent runs only when the monitor judges the signal material. The ledger reads the 5 agent runs inside the three scenario records in `solutions/03-supply-chain-disruption-war-room/reports/runs/`, on Claude Fable 5.2 at medium effort:

| Agent | Runs | Average tokens in / out | Share per signal | EUR per run |
|---|---|---|---|---|
| Disruption monitor | 3 | 5,805 / 804 | 1 | 0.07 |
| Sourcing options agent | 2 | 13,702 / 2,630 | 0.5 (assumption) | 0.20 |
| **One feed signal** | | 12,655 / 2,119 | | **0.17** |

At 2,400 signals a year (assumption: one a month for each of the top 200 suppliers) that is EUR 411 of model cost. Build effort, 180 hours at EUR 95 (assumption), brings the first year to EUR 17,511. Three things to read with it:

- The share 0.5 is an assumption taken from the synthetic feed, where 4 of 8 signals are material. The three recorded runs are examples, not a rate. The share is data in the portfolio file, not code.
- **No benefit is claimed on this line.** The agents have run on synthetic data only, so no company system can have measured a return. The EUR 1,143,000 of open orders they mapped in the recorded single-source halt is an exposure made visible, not a benefit, and the ledger does not count it. The page shows EUR 0, graded "claimed only", and a net first year of minus EUR 17,511.
- The EUR 240,000 is therefore counted once, on the company's line, as calculated. Putting it on both lines would have doubled the calculated total.

The live red-team record of solution 03 is in `reports/redteam/` and is not read, for the same reason as above.

The quality agents have a measured line too, since 30 November 2026, and solution 09 has **two lines for the same reason**. `quality-traceability` is unchanged: the fictional company's claim of EUR 1,200,000, made in a budget round before anything ran, graded "claimed only", with an assumed cost. `quality-challenger` is what this repository has built and run: the traceability investigator and the scope challenger, priced together **per scope decision**, one complaint case taken to the page a person signs. The ledger reads the three case records of 29 November 2026 in `solutions/09-complaint-to-root-cause-quality-agent/reports/runs/`, on Claude Fable 5.2 at medium effort:

| Recorded case | Tokens in / out | EUR per case |
|---|---|---|
| machine-drift | 409,314 / 12,808 | 3.48 |
| supplier-lot-split | 352,462 / 16,353 | 3.20 |
| second-complaint | 513,941 / 16,748 | 4.40 |
| **One scope decision (average of the three)** | 425,239 / 15,303 | **3.69** |

At 60 scope decisions a year (assumption: 1,200 complaints, 5% of them needing a scope decision, from solution 09's business case) that is EUR 222 of model cost. Build effort, 80 hours at EUR 95 (assumption), brings the first year to EUR 7,822. Four things to read with it:

- Three cases, one per scenario, are examples, not a rate. The average is shown because the ledger needs one figure per unit; the three single figures stand beside it.
- It is an upper bound: cache reads are counted at the full input price. The euro rate, 0.92 per USD, is an assumption.
- Both agents ran on the top model, although the investigator's registry card says model class mid. The figure is the cost on the top model.
- **No benefit is claimed on this line.** The agents have run on synthetic data only, so no company system can have measured a return. The stock the agents priced or held in the recorded cases is an exposure made visible, not a benefit, and the levers in solution 09's business case are assumptions. The page shows EUR 0, graded "claimed only", and a net first year of minus EUR 7,822. The EUR 1,200,000 stays where it was, on the company's line, as a claim without evidence.

Each case leaves two files, the run and the record of the page a person signs. The ledger reads the run and skips the record, so a case is counted once. The red-team records of solution 09 are in `reports/redteam/` and are not read.

The benefit side of that line is still the company's measurement of tickets **closed** without a person. The page says so on the line: a closure that comes back within seven days is not a saving. Designed: from the next quarter the measurement record counts verified resolutions only, from the verifier's findings.

## The three scenarios

| Scenario | The question |
|---|---|
| `pays-back` | The service desk agent is the largest line by number of runs. Does it pay back, and on what evidence? |
| `benefit-without-evidence` | The quality agent carries EUR 1.2m of claimed benefit and the budget round is next week. What is that figure worth? |
| `cost-growing` | The supply chain monitor runs as often as it did in June and costs nearly three times as much. Does it keep its budget? |

## Run it

From this folder:

```
python -m ledger scenarios                     what scenarios exist
python -m ledger ledger pays-back              the ledger alone: fixed code, no model, no key
python -m ledger review cost-growing --record  the analyst agent on that ledger, with a real model
python -m ledger reviews --record              every scenario, one after the other
```

A review needs a model key: put it in a file and set `HALDEN_MODEL_KEY_FILE` to its path. `HALDEN_MODEL` and `HALDEN_EFFORT` choose the model and the effort; the default is `claude-fable-5-2` at medium effort. On Windows, set `PYTHONUTF8=1` first. A run costs tokens on that key's account; the ledger will then price its own review, like every other agent.

## What is in this folder

| File | What it is |
|---|---|
| `ledger/ledger.py` | The ledger: lines, grades, totals by grade, cost against use over months |
| `ledger/prices.py` | The dated price table and what a run costs |
| `ledger/runs.py` | The measured side: the run records of the other solutions |
| `ledger/analyst.py` | The agent: what it is told, its tools, and what the harness checks before accepting its note |
| `ledger/review.py` | One review, from the ledger to the page |
| `ledger/board.py` | The page for the Chief AI Officer |
| `data/prices.json` | Model list prices, with the date they were read and their source |
| `data/portfolio.json` | The synthetic AI portfolio of Halden Industrial, and the measurements the company holds |
| `data/scenarios/` | The three scenarios |
| `tests/` | 46 tests, on the scripted stand-in: no key, no cost |
| `BUILD_LOG.md` | Decisions, alternatives set aside, and tokens per step |

## The recorded runs of 20 November 2026

Measured: three reviews, one per scenario, Claude Fable 5.2 at medium effort, started with `python -m ledger reviews --record`, after the two corrections above. Each page and the full record of every turn are in [reports/runs/](reports/runs/). Each scenario ran once: these are observations, not rates.

| Scenario | Page | What the agent recommended | Turns | Seconds | Tokens in / out |
|---|---|---|---|---|---|
| pays-back | [page](reports/runs/pays-back-2026-11-20-claude-fable-5-2.md) | Fund the service desk agent (the one measured benefit); build the evidence for the other two | 3 | 25.56 | 14,178 / 2,940 |
| cost-growing | [page](reports/runs/cost-growing-2026-11-20-claude-fable-5-2.md) | Do not leave the supply chain monitor's budget unchanged; fund the service desk agent; build the evidence for the quality agent | 4 | 28.94 | 17,429 / 3,141 |
| benefit-without-evidence | [page](reports/runs/benefit-without-evidence-2026-11-20-claude-fable-5-2.md) | The quality agent's EUR 1,200,000 is worth nothing for this budget round: build the evidence | 4 | 43.10 | 23,931 / 4,818 |

These runs were made before the service desk line was measured (23 November 2026). Their pages show that line as it was then: an assumed cost of EUR 20,953 and the owner "Head of IT Operations". They are kept unchanged as records of what the agent was given.

**A fourth run, 24 November 2026, on the measured line:** `pays-back` again, [page](reports/runs/pays-back-2026-11-24-claude-fable-5-2.md), 5 turns, 33.55 seconds, 27,172 tokens in and 3,842 out, USD 0.37, EUR 0.34. The agent recommends funding the service desk line at EUR 35,157 of measured first-year cost, and repeats the ledger's caveat in its own words: the measurement counts closures, not fixes that held, "so the true figure is lower by an unknown amount". The first thing it asks to measure is the share of closed tickets that come back within seven days.

Together: 55,538 tokens in and 10,899 out, USD 0.88 at the list prices in `data/prices.json`, EUR 0.81 at the stated rate. Three reviews of a five-agent portfolio cost less than a euro; what they cost in reading time is the point, not what they cost in tokens.

In the `cost-growing` run the agent named the agent whose cost is running away, as the harness requires, and did the comparison itself: 720 runs in June against 736 in October, EUR 1,104 of monthly cost against EUR 3,101, and it noticed that October alone cost about half of what was planned for the whole year.

## What the first real runs found, 20 November 2026

Three reviews ran on Claude Fable 5.2, one per scenario, and the analyst agent found two faults in the ledger it was given. Both are fixed, and both are the reason to run an agent over your own numbers rather than only a report:

1. **A line priced at zero.** The service desk agent costs a tenth of a cent a run. The ledger rounded that to zero before multiplying it by 46,000 runs, so a whole year of running cost came out as EUR 0. The agent wrote that the running cost "is recorded as zero; that must be corrected". The unit cost is now kept at full precision and only the yearly figure is rounded.
2. **Two different states confused.** The agent read the Control Tower card for the service desk agent, saw "designed", and refused to recommend funding a benefit measured in July to September: a measurement cannot belong to an agent that never ran. It was right to ask, and the ledger was wrong to show it that way. The card's state is what this repository has behind the blueprint; whether the agent runs at Halden is a property of the company. The portfolio now states both and the tool names them apart.

The runs that found this were made before the fix and are not published: their figures came from the ledger as it was, so they would publish wrong numbers with right reasoning. The runs in `reports/runs/` are the ones made after both corrections.

## What has to exist before this solution is called working

1. A review run with a real model, recorded in `reports/runs/`.
2. The ledger reading its own review runs, so the cost of the value ledger itself appears as a line in the ledger.
3. More than one measurement in the portfolio, so the `measured` grade is not carried by a single record.

## Limits

- All data is synthetic and belongs to the fictional company Halden Industrial, except the cost of the Sentinel line, of the service desk line, of the war room line (`sourcing-options`) and of the quality line (`quality-challenger`).
- The ledger prices tokens. It does not price the people who run the agents, the systems they call or the licences underneath; build effort is in, as an assumption.
- The euro rate is an assumption stated in `data/prices.json`.
- The grade says how good the evidence is, not whether the measurement was well designed. A badly designed measurement still grades as `measured`; the analyst agent is asked to say what was measured and over what period, so a reader can judge it.
