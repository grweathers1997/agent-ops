# agent-ops

George's personal agent system. One hub, five specialists. Each agent produces a short, structured output; the supervisor reads them all and escalates only exceptions.

| Agent | Job | Cadence | Output |
|---|---|---|---|
| supervisor (incl. triage / cut) | Reads all agent outputs, scores every live project, flags what to cut | Weekly (Sun) | `ledger/weekly-digest.md` + `needs-george` only on exceptions |
| model-auditor | One honest scoreboard for every betting/forecasting model vs. closing line | Daily ingest, weekly report | `ledger/models.csv`, `ledger/models-report.md` |
| thesis-breaker | Hunts only for evidence *against* Boulder Watch and the bearish V2 thesis | Weekly | `ledger/disconfirming.md` |
| red-team | Adversarial review of any analysis, per George's pressure-testing protocol | On label `red-team` | PR/issue comment |
| deal-screener | Scores acquisition listings against George's criteria | Daily | `ledger/deals.csv` |

Build order: scaffold → model-auditor → supervisor/triage → the rest.

See `PROTOCOL.md` for how Claude, GPT and George work in this repo.
