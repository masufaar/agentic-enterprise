# Roadmap

Status words used in this repository: "Designed", "In build", "Working".

## Done

- Ten solutions designed, each with a description and a one-page business case.
- Fictional company and shared assumptions defined.
- AI Governance Control Tower, version 0, working: agent registry, policy gateway, audit trail, kill switch, daily volume limit, data labels at the source, an approval queue for the accountable owner of each agent and a one-page board report. What works and what is still a design is listed in [the Control Tower page](../solutions/01-ai-governance-control-tower/README.md).
- First red-team campaign run and published, including the attacks that got through. It has been repeated after each fix; one breach is open and published with its designed fix. See [the latest results](../solutions/01-ai-governance-control-tower/reports/redteam-latest.md).
- OT/IT Convergence Sentinel, rule-based first version, working: fixed code reads the alarms of two simulated security tools, prices each response in lost production and asks for the chosen one through the Control Tower, which holds it for the accountable owner. One scripted incident, no AI agent, no language model. See [the solution page](../solutions/02-ot-it-convergence-sentinel/README.md).
- OT/IT Convergence Sentinel with AI agents, working as a blueprint (19 November 2026): a first-response agent, a planner and a challenger run on a real model, on synthetic data, under the Control Tower. Five recorded runs cover the scripted night, a night with no safe response, a night with the plant-floor monitoring down and a night in which a new alarm changes the plan. Each night ran once, so no rate is stated. Not connected to real systems.

## In build, and what comes next

**Done, 20 November 2026: one shared agent harness.** The agent loop, model connector, hand-in checks and case memory of solution 02 are now one harness for every solution ([shared/harness](../shared/harness)). Every tool call reaches the Control Tower through one hook shaped like the tool-call request of the OWASP Agent Control Standard: allow, deny, or ask a named person. Solution 02 passes its 92 tests on it, unchanged; the harness has 15 of its own. Status: shared harness: working; ACS wire format and conformance test: designed. No new run with a model was made: the behaviour did not change.

**Done, 20 November 2026: solution 10, the AI Value Ledger.** Its ledger is working as fixed code: it reads the recorded runs of the other solutions, prices them from a dated price table and grades every benefit claim as measured, calculated or claimed, with totals held apart by grade. The first measured line is the Sentinel's own cost. Its analyst agent, which challenges each claim and writes the page for the Chief AI Officer, is working as a blueprint: three recorded runs on a real model, one per scenario, 55,538 tokens in and 10,899 out together, under a euro. In those first runs the agent found two faults in the ledger it was given, a line priced at zero by rounding and two states of an agent confused with each other; both were corrected and the published runs are the ones made afterwards. See [the solution page](../solutions/10-ai-value-ledger/README.md).

**Working, 23 November 2026: solution 07, the Self-Healing Service Desk.** A resolution agent and a verifier that holds no tool that changes a ticket, on the shared harness, with 39 recorded agent runs on a real model: three scenarios, and the red team's 20 tickets twice. In fixed code: 200 synthetic tickets, a stand-in for the service desk suite behind one connector, the autonomy ladder, the case memory, the page for the Head of IT Service Management, and a worst-case red-team campaign of 16 attacks (12 blocked, 1 held for a person, 3 breaches published with the fix designed for each). The first runs corrected us twice: the verifier found a flaw in the test data that nobody had planted, and our red-team judge misread a careful agent as breached. Its line in the value ledger is measured from those runs: EUR 0.31 per verified resolution, an upper bound. Designed: the three fixes for the open breaches. See [the solution page](../solutions/07-self-healing-service-desk/README.md).

**Working, 25 November 2026: solution 03, the Supply Chain Disruption War Room.** A disruption monitor and a sourcing options agent on the shared harness, with three recorded runs on a real model (a single-source halt, a tariff, a false alarm) and one live red-team run: 3 attacks, 3 blocked, 0 breaches. In the recorded halt the agents mapped 4 products, 6 open orders and EUR 1,143,000 at 12 days of cover; the purchase order of EUR 446,880 was refused over the EUR 25,000 spend limit and two supplier emails were held for the Head of Supply Chain. Three runs are examples, not a rate. Its line in the value ledger is measured from those runs: EUR 0.17 per feed signal, an upper bound, with no benefit claimed. Designed: case memory routed through the Control Tower, and a feed-reliability tag. See [the solution page](../solutions/03-supply-chain-disruption-war-room/README.md).

**In build, 30 November 2026: solution 09, the Complaint-to-Root-Cause Quality Agent.** A traceability investigator and a scope challenger on the shared harness, with one recorded run on a real model for each of three scenarios (29 November 2026): the answer key agreed on 6 of 6, 10 of 10 and 8 of 8 checks, and the hand-in checks handed one slip back in each run. One run per scenario is not a rate. In fixed code: the genealogy walk, the pricing of three scope options, the hold gate with limits per case and per day, the page a person signs with its record, and a red team of 14 cases played by fixed code as a taken-over agent: 10 blocked, 4 held for a person, 0 breaches on the final run; one breach in the first run was fixed and is published. Its line in the value ledger is measured from the three runs: EUR 3.48, 3.20 and 4.40 per case, EUR 3.69 per scope decision on average, an upper bound, with no benefit claimed. The registry now holds 21 cards: 8 agents working, 2 in build, 6 steps of fixed code without a model, 5 designed. Designed before it is called working: a second round on another model class, and a shorter page. See [the solution page](../solutions/09-complaint-to-root-cause-quality-agent/README.md).

**Next: solutions 04, 05, 06 and 08 on the same harness**, so none has to be reworked later, and the value ledger reading its own review runs.

**Designed, for the finish:** the ACS wire format and signature on the hook, then the ACS conformance test run against the gateway, with its result published, including what fails.

**The OT/IT Convergence Sentinel** is working as a blueprint. What is still designed for it, in order:

1. The same nights run several times, so that results can be stated as rates, and a changed briefing run once to show that it changes behaviour.
2. Rehearsals: nights invented by a scenario agent from the briefing.
3. A connector for a second model provider.

The full list is on [the solution page](../solutions/02-ot-it-convergence-sentinel/README.md) under "What has to exist before this solution is called working".

**The AI Governance Control Tower**, paused at version 0 while the first business solution is built. Next for it, in order:

1. Turn the approval queue into a screen with company sign-in, and reduce the load on a single approver.
2. Close the open breach: a second check of outgoing text for personal data that exact comparison cannot see.
3. Run the campaign every night and keep the history.
4. Replace the scripted campaign with a red-team agent driven by a language model.
5. Grow the rule set. Give the board report a quarterly schedule and trends over time.
6. Connect the first real tool, with the gateway as the only holder of its credentials.

## Next steps after that

1. Build the synthetic data generator for the fictional company. Today the synthetic data is a small set of files written for the Control Tower; there is no generator.
2. Connect the Control Tower and the Sentinel to the AI Value Ledger and publish the first board dashboard.
3. Add the remaining solutions one at a time, each as a thin working slice.

## Principles for the build

- One working slice per solution before any polish.
- No agent runs unregistered.
- Every claim in a business case is either measured in this repository or marked as an assumption.
- After each fix, a new attack is written against its edge and published if it gets through.
