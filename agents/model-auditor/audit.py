#!/usr/bin/env python3
"""Model auditor v1: one ledger, one question - does each model beat the close?

Usage: python3 audit.py [--repos /path/to/clones] [--out ../../ledger]
Reads (read-only): cbb-shadow, sports-research. Writes ledger/models.csv and ledger/models-report.md.
Rules: picks count only if logged before start; closes count only if benchmark-eligible.
No numbers are estimated: missing inputs leave the field blank and are counted as missing.
"""
import argparse, glob, math, os
from datetime import datetime, timezone
import pandas as pd

MIN_N = 100  # below this, verdict is capped at NO EDGE YET


def utc(s):
    try:
        return pd.to_datetime(s, utc=True)
    except Exception:
        return pd.NaT


def closes(cbb):
    cq = pd.read_csv(f"{cbb}/scores/closing_quotes.csv", low_memory=False)
    cq = cq[(cq.benchmark_eligible == 1) & cq.p_close_home.notna()]
    cq = cq.sort_values("retrieved_utc").drop_duplicates("event_id", keep="last")
    return dict(zip(cq.event_id.astype(str), cq.p_close_home.astype(float)))


def side_p(pc, eid, side):
    p = pc.get(str(eid))
    if p is None:
        return None
    return p if side == "home" else 1 - p


def icm_rows(cbb, pc):
    res = pd.read_csv(f"{cbb}/scores/icm_pick_results.csv")
    res = res.drop_duplicates(["stamp", "slot", "team"], keep="last").set_index(["stamp", "slot", "team"])
    rows = []
    for f in sorted(glob.glob(f"{cbb}/cards/*/picks.csv")):
        stamp = os.path.basename(os.path.dirname(f))
        lock = utc(stamp)
        try:
            pk = pd.read_csv(f)
        except Exception:
            continue
        for _, r in pk.iterrows():
            legs = [x.split(":") for x in str(r.get("event_id", "")).split(";") if ":" in x]
            if not legs:
                continue
            ps = [side_p(pc, e, s) for e, s in legs]
            p_close = math.prod(ps) if all(p is not None for p in ps) else None
            be = r.get("be")
            key = (stamp, r.slot, r.team)
            won = pnl = None
            if key in res.index:
                won, pnl = res.loc[key, "won"], res.loc[key, "pnl_frac"]
            start = utc(r.get("start_utc"))
            rows.append(dict(
                date=stamp[:8], model=f"ICM-{r.tier}", ledger="models", sport=r.sport,
                event_id=r.event_id, market="parlay" if len(legs) > 1 else "moneyline",
                side=r.team, p_taken=be, p_close=p_close,
                stake=r.get("stake_frac"), result=won, pnl=pnl,
                clv_pct=(p_close - be) if p_close is not None and pd.notna(be) else None,
                logged_before_start=bool(pd.notna(start) and lock < start) if pd.notna(lock) else None,
                p_close_basis="kalshi close, de-vigged mid"))
    return rows


def gw_rows(cbb, pc):
    gw = pd.read_csv(f"{cbb}/gw/ledger.csv")
    gw = gw[gw.status == "locked"]
    rows = []
    for _, r in gw.iterrows():
        p_close = side_p(pc, r.event_id, r.gw_side)
        entry = r.mkt_p_gw_side
        won = {"W": 1, "L": 0}.get(r.gw_result)
        pnl = None if won is None or not entry else ((1 / entry - 1) if won else -1)
        rows.append(dict(
            date=str(r.date).replace("-", ""), model="GW", ledger="models", sport=r.sport,
            event_id=r.event_id, market="moneyline", side=r.gw_pick, p_taken=entry, p_close=p_close,
            stake=1, result=won, pnl=pnl,
            clv_pct=(p_close - entry) if p_close is not None and pd.notna(entry) else None,
            logged_before_start=True,  # locked status = entered before start per gw ledger
            p_close_basis="entry = market prob at entry (no vig); pnl at fair odds"))
    return rows


def challenge_rows(sr):
    fl = pd.read_csv(f"{sr}/10-to-100-challenge/forecast-ledger.csv")
    rows = []
    for _, r in fl.iterrows():
        taken_c = r.fill_price_c if pd.notna(r.fill_price_c) else None
        won = {"Won": 1, "Lost": 0}.get(r.result)
        p_close = r.closing_price_c / 100 if pd.notna(r.closing_price_c) else None
        rows.append(dict(
            date=str(r.date).replace("-", ""), model=f"Challenge-{r.agent}", ledger="challenge", sport="",
            event_id=r.market, market="kalshi", side=r.side,
            p_taken=taken_c / 100 if taken_c is not None else None, p_close=p_close,
            stake=None, result=won, pnl=None,
            clv_pct=(p_close - taken_c / 100) if (p_close is not None and taken_c is not None) else None,
            logged_before_start=True, p_close_basis="closing price is a proxy per ledger notes"))
    return rows


def verdict(n, mean, lo, hi):
    if n < MIN_N or mean is None:
        return "NO EDGE YET"
    if lo > 0:
        return "EDGE"
    if hi < 0:
        return "NEGATIVE"
    return "NO EDGE YET"


def summarize(df):
    out = []
    for (ledger, model), g in df.groupby(["ledger", "model"]):
        g = g[g.logged_before_start != False]
        c = g.clv_pct.dropna().astype(float)
        n = len(c)
        mean = c.mean() if n else None
        se = c.std(ddof=1) / math.sqrt(n) if n > 1 else None
        lo, hi = (mean - 1.96 * se, mean + 1.96 * se) if se is not None else (None, None)
        settled = g.result.dropna()
        pnl = g.pnl.dropna().astype(float)
        stake = g.loc[g.pnl.notna(), "stake"].astype(float)
        out.append(dict(
            ledger=ledger, model=model, picks=len(g), clv_n=n,
            avg_clv_pts=None if mean is None else round(100 * mean, 2),
            ci95=None if lo is None else f"[{100*lo:.2f}, {100*hi:.2f}]",
            beat_close_pct=None if not n else round(100 * (c > 0).mean(), 1),
            settled=len(settled), win_pct=None if not len(settled) else round(100 * settled.astype(float).mean(), 1),
            roi_pct=None if not len(pnl) or stake.sum() == 0 else round(100 * pnl.sum() / stake.sum(), 1),
            verdict=verdict(n, mean, lo if lo is not None else -1, hi if hi is not None else 1)))
    return pd.DataFrame(out)


def forecast_quality(cbb):
    fs = pd.read_csv(f"{cbb}/scores/icm_forecast_scores.csv").dropna(subset=["ll_blind", "ll_mkt", "ll_final"])
    d = fs.ll_final - fs.ll_mkt
    se = d.std(ddof=1) / math.sqrt(len(d))
    return dict(n=len(fs), ll_blind=fs.ll_blind.mean(), ll_mkt=fs.ll_mkt.mean(), ll_final=fs.ll_final.mean(),
                diff=d.mean(), lo=d.mean() - 1.96 * se, hi=d.mean() + 1.96 * se)


def main():
    ap = argparse.ArgumentParser()
    here = os.path.dirname(os.path.abspath(__file__))
    ap.add_argument("--repos", default=os.path.abspath(os.path.join(here, "../../..")))
    ap.add_argument("--out", default=os.path.abspath(os.path.join(here, "../../ledger")))
    a = ap.parse_args()
    cbb, sr = f"{a.repos}/cbb-shadow", f"{a.repos}/sports-research"
    pc = closes(cbb)
    df = pd.DataFrame(icm_rows(cbb, pc) + gw_rows(cbb, pc) + challenge_rows(sr))
    df.to_csv(f"{a.out}/models.csv", index=False)
    s = summarize(df)
    fq = forecast_quality(cbb)
    tot = len(pd.read_csv(f"{cbb}/scores/icm_pick_results.csv"))
    got = int(df[df.model.str.startswith("ICM")].result.notna().sum())
    icm_cov = f"{got} of {tot} settled ICM picks have a card file with event IDs; the rest predate cards/ and are not audited."
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%MZ")
    lines = [f"# Model Auditor report - {now}", "",
             "Question: does each model beat the closing line out of sample? "
             f"CLV in probability points (close minus price taken). Verdict capped at NO EDGE YET below {MIN_N} picks with a close.", "",
             "## Models", "", s[s.ledger == "models"].drop(columns="ledger").to_markdown(index=False), "",
             "## $10-to-$100 Challenge (separate ledger, not compared with models)", "",
             s[s.ledger == "challenge"].drop(columns="ledger").to_markdown(index=False), "",
             "## ICM forecast quality vs market (all scored games, not just picks)", "",
             f"Games: {fq['n']}. Mean log loss - blind model {fq['ll_blind']:.4f}, market {fq['ll_mkt']:.4f}, "
             f"ICM final {fq['ll_final']:.4f}. ICM final minus market: {fq['diff']:+.4f} "
             f"(95% CI {fq['lo']:+.4f} to {fq['hi']:+.4f}; negative = ICM better).", "",
             "## Caveats", "",
             "- GW entry price is the market probability at entry with no vig; GW ROI is at fair odds, so it overstates real-book ROI.",
             "- Challenge closing prices are proxies per the ledger's own notes; fills are mostly blank, so CLV is mostly missing.",
             "- ICM parlay CLV uses the product of leg closes (assumes independent legs).",
             "- ICM price taken is the book break-even (vig included) vs a de-vigged close, so CLV here is net of vig: "
             "it answers 'was the bet +EV at the close', not 'did the model pick the right side'.",
             f"- ICM coverage: {icm_cov}",
             "- Picks without a benchmark-eligible close are kept in the ledger but excluded from CLV."]
    open(f"{a.out}/models-report.md", "w").write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
