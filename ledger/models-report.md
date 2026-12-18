# Model Auditor report - 2026-12-18 00:00Z

Question: does each model beat the closing line out of sample? CLV in probability points (close minus price taken). Verdict capped at NO EDGE YET below 100 picks with a close.

## Models

| model      |   picks |   clv_n |   avg_clv_pts | ci95           |   beat_close_pct |   settled |   win_pct |   roi_pct | verdict     |
|:-----------|--------:|--------:|--------------:|:---------------|-----------------:|----------:|----------:|----------:|:------------|
| GW         |     296 |     224 |         -0.25 | [-0.67, 0.17]  |             45.5 |       281 |      54.4 |      -4   | NO EDGE YET |
| ICM-LEAN   |      12 |       0 |        nan    | nan            |            nan   |        12 |      91.7 |      -1.5 | NO EDGE YET |
| ICM-PARLAY |      22 |      22 |         -3.44 | [-4.40, -2.49] |              9.1 |        22 |      50   |      -5.3 | NO EDGE YET |
| ICM-SHADOW |      34 |      34 |         -2.99 | [-3.88, -2.10] |             17.6 |        34 |      32.4 |     nan   | NO EDGE YET |

## $10-to-$100 Challenge (separate ledger, not compared with models)

| model            |   picks |   clv_n |   avg_clv_pts |   ci95 |   beat_close_pct |   settled |   win_pct |   roi_pct | verdict     |
|:-----------------|--------:|--------:|--------------:|-------:|-----------------:|----------:|----------:|----------:|:------------|
| Challenge-Claude |      13 |       0 |           nan |    nan |              nan |        13 |         0 |       nan | NO EDGE YET |
| Challenge-GPT    |      10 |       0 |           nan |    nan |              nan |        10 |        40 |       nan | NO EDGE YET |

## ICM forecast quality vs market (all scored games, not just picks)

Games: 3858. Mean log loss - blind model 0.5160, market 0.4802, ICM final 0.4804. ICM final minus market: +0.0002 (95% CI +0.0001 to +0.0003; negative = ICM better).

## Caveats

- GW entry price is the market probability at entry with no vig; GW ROI is at fair odds, so it overstates real-book ROI.
- Challenge closing prices are proxies per the ledger's own notes; fills are mostly blank, so CLV is mostly missing.
- ICM parlay CLV uses the product of leg closes (assumes independent legs).
- ICM price taken is the book break-even (vig included) vs a de-vigged close, so CLV here is net of vig: it answers 'was the bet +EV at the close', not 'did the model pick the right side'.
- ICM coverage: 68 of 124 settled ICM picks have a card file with event IDs; the rest predate cards/ and are not audited.
- Picks without a benchmark-eligible close are kept in the ledger but excluded from CLV.
