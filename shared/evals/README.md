# Shared evaluation: one record, one scorecard, for every agent

**Status: In build (1 December 2026). No model is involved: this code only reads runs that were already recorded.**

The issue: each solution scores its agents in its own way, so a board cannot compare two agents or see at once which one got worse. The answer is one run record that every recorded run is read into, one frozen set of cases, and one scorecard per agent on its registry card in the AI Governance Control Tower.

| Part | Status | What it does |
|---|---|---|
| `record.py` | Working, tested | The one run record: who ran, on which model, how it ended, tokens, seconds, tool calls, every yes/no check, and what the control layer refused or handed back. It names the recorded file with a hash and copies no tool input or result. |
| `adapters/solution_09.py` | Working, tested | Reads the three recorded real-model runs of solution 09 into run records. |
| Adapters for solutions 02, 03, 07, 10 | Designed | |
| Trace export (OpenTelemetry generative-AI conventions v0.1.0, status Development) | Designed | |
| Frozen sets with a hash, first baseline | Designed | |
| Scorecard per agent on the registry card and the board report | Designed | |
| Autonomy follows the scorecard; the gate on every change; yes/no judges | Designed | |

Measured on 1 December 2026, by reading the recorded runs of 29 November 2026 (Claude Fable 5.2, effort medium; one run per scenario, which is an example and not a rate):

| Scenario | Yes/no checks passed | Tool calls | Seconds to the page | Cost (list prices; the euro rate is an assumption) |
|---|---|---|---|---|
| machine-drift | 9 of 9 | 70 | 116.3 | EUR 3.48 |
| second-complaint | 11 of 11 | 65 | 146.9 | EUR 4.40 |
| supplier-lot-split | 14 of 14 | 93 | 145.7 | EUR 3.20 |

Limits. Reading recorded runs proves the checks, not the model. All data is synthetic and belongs to the fictional company Halden Industrial; nothing is connected to a real system.

Tests: `cd shared; python -m pytest tests/test_evals_record.py` (7 tests, no model and no key).
