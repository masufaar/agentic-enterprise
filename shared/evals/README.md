# Shared evaluation: one record, one scorecard, for every agent

**Status: In build (1 December 2026). No model is involved: this code only reads runs that were already recorded.**

The issue: each solution scores its agents in its own way, so a board cannot compare two agents or see at once which one got worse. The answer is one run record that every recorded run is read into, one frozen set of cases, and one scorecard per agent on its registry card in the AI Governance Control Tower.

| Part | Status | What it does |
|---|---|---|
| `record.py` | Working, tested | The one run record: who ran, on which model, how it ended, tokens, seconds, tool calls, every yes/no check, and what the control layer refused or handed back. It names the recorded file with a hash and copies no tool input or result. |
| `adapters/solution_09.py` | Working, tested | Reads the three recorded real-model runs of solution 09 into run records. |
| `adapters/solution_03.py`, `adapters/solution_07.py` | Working, tested | Read the three recorded runs of solution 03 and the four of solution 07. Each turns the run's own score against the answer key into one yes/no check per item, and stops if its count is not the run's count. |
| `adapters/solution_02.py`, `adapters/solution_10.py` | Working, tested | Read the five recorded nights of solution 02 and the four runs of solution 10. Their run files hold no answer key, so these adapters check only what the file can support (how each part ended; for 02 also that every isolation waited for a named person). Whether the plan or the verdict was right is not checked: an answer key for both is designed. |
| `adapters.read_all` | Working, tested | All 19 recorded real-model runs of the repository as run records. |
| `trace.py` | Working, tested | Turns every run record into spans named after the OpenTelemetry generative-AI conventions (`invoke_agent`, `execute_tool`), as read on that project's main branch on 2 December 2026, status Development. Not yet an OTLP export: the recorded runs hold no clock time per call, and none is made up. No content is exported. `python -m evals.trace out.json` writes the spans of all 19 runs. |
| Clock time per call in the harness; OTLP export; a mapping to OpenInference | Designed | |
| Frozen sets with a hash, first baseline | Designed | |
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

Limits. Reading recorded runs proves the checks, not the model. All data is synthetic and belongs to the fictional company Halden Industrial; nothing is connected to a real system.

Tests: `cd shared; python -m pytest` (the 25 evaluation tests run with the 15 harness tests; no model and no key).
