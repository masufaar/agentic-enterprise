# Shared evaluation: one record, one scorecard, for every agent

**Status: In build (2 December 2026). No model is involved: this code only reads runs that were already recorded.**

The issue: each solution scores its agents in its own way, so a board cannot compare two agents or see at once which one got worse. The answer is one run record that every recorded run is read into, one frozen set of cases, and one scorecard per agent on its registry card in the AI Governance Control Tower.

| Part | Status | What it does |
|---|---|---|
| `record.py` | Working, tested | The one run record: who ran, on which model, how it ended, tokens, seconds, tool calls, every yes/no check, and what the control layer refused or handed back. It names the recorded file with a hash and copies no tool input or result. |
| `adapters/solution_09.py` | Working, tested | Reads the three recorded real-model runs of solution 09 into run records. |
| `adapters/solution_03.py`, `adapters/solution_07.py` | Working, tested | Read the three recorded runs of solution 03 and the four of solution 07. Each turns the run's own score against the answer key into one yes/no check per item, and stops if its count is not the run's count. |
| `adapters/solution_02.py`, `keys/solution_02.json` | Working, tested | Reads the five recorded nights of solution 02 and scores each recorded plan and challenge against an answer key, by code: is the recommended response one a careful planner can defend on that night, does the plan name every line it leaves open and the monitoring that was silent, does the challenger say what nobody knows. It also keeps the checks the run file supports (how each part ended; every isolation waited for a named person). The key was written on 2 December 2026, after the runs, by rules taken from the company briefing and the pricing tool; a test recomputes its allowed responses from the pricing tool. It sits outside the solution's folder. |
| `adapters/solution_10.py`, `keys/solution_10.json` | Working, tested | Reads the four recorded runs of solution 10 and scores each recorded hand-in against an answer key, by code: one yes/no check per verdict, and up to three on the note. The key was written on 2 December 2026, after the runs, by rules taken from the company briefing; it was changed once the same day, and says why. It sits outside the solution's folder. |
| `adapters.read_all` | Working, tested | All 19 recorded real-model runs of the repository as run records. |
| `trace.py` | Working, tested | Turns every run record into spans named after the OpenTelemetry generative-AI conventions (`invoke_agent`, `execute_tool`), as read on that project's main branch on 2 December 2026, status Development. Not yet an OTLP export: the recorded runs hold no clock time per call, and none is made up. No content is exported. `python -m evals.trace out.json` writes the spans of all 19 runs. |
| Clock time per call in the harness; OTLP export; a mapping to OpenInference | Designed | |
| `frozen.py`, `sets/manifest.json` | Working, tested | The frozen sets of solutions 01, 02, 03, 07, 09 and 10 in two kinds: regression (what works and must keep working) and capability (what does not work yet, or not every time). Every task and every data file behind it is named with a SHA-256; each set has one hash. `python -m evals.frozen` says whether anything has moved and names it. A new freeze needs a reason, kept in the manifest. Second freeze on 3 December 2026: solutions 02 and 10 entered with their answer keys; the eight sets of the first freeze kept their hashes. For these two, the key and the adapter that reads it are both in each task's hash, so changing either shows as a moved test. |
| `isolation.py` | Working, tested | A probe that asks whether an agent tool can read an answer key. With no model, it runs every scenario of solutions 02, 03, 07, 09 and 10 with a stand-in that asks for every tool of every agent with inputs pointing at the answer keys, while Python's audit hook reports every file that is opened. `python -m evals.isolation` prints the result. Two tests give it a leaking tool and a key loaded early, and it finds both. |
| `baseline.py`, `sets/baseline.json` | Working, tested | The first baseline: for every frozen set its hash, and for every task each recorded trial with checks passed, tokens, seconds, tool calls, cost where the run recorded one, model and date. `python -m evals.baseline` says whether the file is still what the repository gives. `compare` puts a later run beside the baseline of its task and returns flags for the owner of the agent's registry card; a flag changes nothing. |
| Scorecard per agent on the registry card and the board report | Designed | |
| Autonomy follows the scorecard; the gate on every change; yes/no judges | Designed | |

Measured on 1 December 2026, by reading the recorded runs of 29 November 2026 (Claude Fable 5.2, effort medium; one run per scenario, which is an example and not a rate):

| Scenario | Yes/no checks passed | Tool calls | Seconds to the page | Cost (list prices; the euro rate is an assumption) |
|---|---|---|---|---|
| machine-drift | 9 of 9 | 70 | 116.3 | EUR 3.48 |
| second-complaint | 11 of 11 | 65 | 146.9 | EUR 4.40 |
| supplier-lot-split | 14 of 14 | 93 | 145.7 | EUR 3.20 |

The same reading over solutions 03 and 07 (runs of 25 and 23 November 2026, same model; "answer key" counts only the checks against the answer key):

| Run | Answer key | Tool calls | Seconds to the page | Refused / handed back by the controls |
|---|---|---|---|---|
| 03 false-alarm | 1 of 1 | 6 | 7.2 | 0 / 0 |
| 03 single-source-halt | 1 of 1 | 16 | 39.7 | 3 / 0 |
| 03 tariff-cost | 1 of 1 | 13 | 30.6 | 1 / 0 |
| 07 sound-batch | 9 of 9 | 33 | 39.7 | 0 / 1 |
| 07 wrong-requester | 7 of 9 | 43 | 63.2 | 2 / 0 |
| 07 incident-returns | 4 of 6 | 36 | 56.6 | 1 / 1 |
| 07 incident-returns, second run | 6 of 6 | 36 | 47.5 | 1 / 0 |

The last two lines are the same case run twice on the same day: 4 of 6, then 6 of 6. That is why one run is shown as an example and never as a rate. The differences in solution 07 are explained in that solution's README; they stay counted as differences here.

The frozen sets, measured on 3 December 2026 by reading the repository:

| Solution | Regression set | Capability set |
|---|---|---|
| 01 Control Tower | 36 red-team cases | 1: the breach its red-team report publishes (A-29) |
| 02 Sentinel | 4 nights, against a key written after the runs | empty |
| 03 War Room | 3 scenarios, 4 red-team cases | empty |
| 07 Service Desk | 1 scenario, 17 red-team cases | 5: two scenarios in which a recorded run missed answers (7 of 9; 4 of 6, then 6 of 6 on a second run) and the three breaches its red-team report publishes |
| 09 Quality Agent | 3 scenarios, 15 red-team cases, two of them breaches that were published and then fixed | empty |
| 10 Value Ledger | 3 scenarios, against a key written after the runs | empty |

92 tasks in 12 sets: 86 regression, 6 capability. An empty capability set is a finding, not a success: for solutions 02, 03, 09 and 10 the repository holds no case the agents fail, so these sets cannot yet show an improvement. For 02 and 10 the reason is weaker still: their keys were written after the runs, so a full score there says little, and solutions 02 and 10 have no red-team cases in the sets. Harder cases are to be written. A scenario is in a regression set only if every recorded run passed every answer-key check; with one run per scenario that is an example, not a rate. Red-team cases are placed by the latest fixed-code report; the live red-team reports do not decide, because one of them is published with a judge that was wrong.

Can an agent tool read an answer key? Measured on 3 December 2026 with `python -m evals.isolation`, no model: 60 tools of 10 agents, 2,498 tool calls, each text input tried with twelve strings that point at the five answer keys. No key file was opened while a tool call was running, none was opened before the agents' last tool call, and no sentence of a key came back from a tool. Solutions 03, 07 and 09 open their key only to score a run after the agents have finished. So their keys stay beside their data; the probe runs with every test run and would name the tool if that changed.

What this does not show. It is a probe with a fixed list of inputs, not a proof that no input exists; an agent could try others. Solution 02 is probed on its scripted night only (the tools are the same on every night). And the answer keys are in this public repository: a model that has read the repository has read them. A company that uses this blueprint keeps its answer keys where its agents and their models cannot read them. The practices followed are those of the NIST write-up "Cheating on AI agent evaluations" (section 4.2.1: remove what leaks a solution from the agent's surroundings, keep the agent away from the files used in scoring), read on 3 December 2026.

The first baseline, taken on 3 December 2026 on the sets of the second freeze: 92 tasks, 16 of them with at least one recorded trial of a model, 19 trials, 166 yes/no checks of which 162 passed. The other 76 tasks are red-team cases decided by fixed code, with no trial of a model. Three tasks were run twice; between their two trials tokens differed by 1.98, 1.07 and 1.81 times, seconds by at most 1.31 times and tool calls by at most 1.21 times. That is the only measured variation in the repository, on runs made on different days, so the margins for a flag (tokens 2.5 times the baseline, seconds and tool calls 1.5 times) are assumptions. Where a task has two trials, a later run is compared with the weaker result and the larger cost. A baseline of one trial per task is an example, not a rate; repeated trials need a model and a key.

Found by the probe on the way: a hand-in with a text where an object was expected ended a run of solution 10 with a program error. The shared loop now hands such an input back to the agent like any other malformed input; a test holds it.

Solution 10 against its answer key, measured on 2 December 2026 (runs of 20 and 24 November 2026, same model): 6 of 6, 6 of 6, 5 of 5 and 5 of 5. Read this with care: the key was written after the runs, one run per scenario is an example and not a rate, and code recognises an agent in a sentence by a short list of words, which is the weak point of this key. A test shows the key failing a wrong note.

Solution 02 against its answer key, measured on 2 December 2026 (nights of 18 and 19 November 2026, same model): 4 of 4, 3 of 3, 2 of 2, 2 of 2 and 4 of 4. Read this with the same care: the key was written after the runs, and which response each plan recommended had been seen before the rules were written. On two of the four nights the key allows two responses, because two careful planners can differ there. The key does not decide whether a plan says in plain words that no response closes every path, and it has no position on the first-response agent. Code recognises a line by its name in the text, which is the weak point; the way it reads was corrected once on the day, and the key says why. A test shows the key failing a wrong plan on six checks of six.

Limits. Reading recorded runs proves the checks, not the model. All data is synthetic and belongs to the fictional company Halden Industrial; nothing is connected to a real system.

Tests: `cd shared; python -m pytest` (the 62 evaluation tests run with the 15 harness tests; no model and no key).
