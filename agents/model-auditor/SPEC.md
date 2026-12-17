# Model Auditor

One scoreboard for every model. The question it answers: **does this model beat the closing line out of sample?**

## Sources (read-only)
- `sports-research` — Adjacent Possible / MEF work, $10-to-$100 Challenge
- `cbb-shadow` — ICM v2 daily card
- `nfl-2026-review`
- MLB parlay and NHL goalie models, if logs exist

## Ledger schema: `ledger/models.csv`
`date, model, sport, event_id, market, side, odds_taken, closing_odds, stake, result, pnl, clv_pct, logged_before_start`

- `clv_pct` = implied prob at close − implied prob taken
- `logged_before_start` must be true or the pick is excluded (no hindsight)

## Separate ledger
The $10-to-$100 Kalshi Challenge is real money under its own rules. It is audited in the same schema but tagged `ledger=challenge` and kept out of model-vs-model comparisons.

## Weekly report: `ledger/models-report.md`
Per model: picks, ROI, avg CLV, % picks beating close, sample size, verdict (EDGE / NO EDGE YET / NEGATIVE).
Below 100 picks, verdict is capped at NO EDGE YET regardless of ROI.
