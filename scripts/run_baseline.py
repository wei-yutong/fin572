"""Baseline replication of Jacobs & Weber (2015) Table 4 (U.S. evidence) and Table 5 Panel A subperiods.

Usage:  python scripts/run_baseline.py [--first 1962-01] [--last 2008-12] [--tag baseline] [--set key=value ...]
Outputs in output/<tag>/: trades.parquet (one row per round trip), pairs.parquet, calendar_returns.csv,
port_month.csv, formation.csv, params.json, summary.md
"""
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import OUTPUT, PROCESSED, Params  # noqa: E402
from pairs.engine import UTILITIES_FF49, Engine  # noqa: E402
from pairs.panel import load  # noqa: E402

NW_LAGS = 6
SUBPERIODS = {"1962–1977": ("1962-01-01", "1977-12-31"), "1978–1993": ("1978-01-01", "1993-12-31"),
              "1994–2008": ("1994-01-01", "2008-12-31")}
PAPER_T4A = {"N": 103386, "mean_%": 0.97, "t_clustered": 30.41, "pct_converge": 36.2,
             "mean_if_conv_%": 6.38, "mean_if_noconv_%": -2.09, "sd_%": 6.57, "P1_%": -17.83, "P10_%": -7.04,
             "P25_%": -2.73, "P50_%": 1.59, "P75_%": 5.23, "P90_%": 8.21, "P99_%": 15.19,
             "skew": -0.78, "kurtosis": 7.33}
PAPER_SUB = {"1962–1977": 1.49, "1978–1993": 1.09, "1994–2008": 0.24}
PAPER_T4B_ALPHA = {"Model 1 (FF3)": 1.29, "Model 2 (+UMD, STREV, LTREV)": 1.31, "Model 3 (+PS liq, 1968+)": 1.32}


def event_time(tr: pd.DataFrame) -> dict:
    r = tr.ret
    if len(r) < 10:
        return {"N": len(r)}
    res = sm.OLS(r.values, np.ones(len(r))).fit(cov_type="cluster",
                                                 cov_kwds={"groups": pd.factorize(tr.signal_date)[0]})
    conv = tr.reason == "converged"
    q = r.quantile([.01, .10, .25, .50, .75, .90, .99]) * 100
    return {"N": len(r), "mean_%": 100 * r.mean(), "t_clustered": res.tvalues[0],
            "pct_converge": 100 * conv.mean(), "mean_if_conv_%": 100 * r[conv].mean(),
            "mean_if_noconv_%": 100 * r[~conv].mean(), "sd_%": 100 * r.std(),
            "P1_%": q[.01], "P10_%": q[.10], "P25_%": q[.25], "P50_%": q[.50], "P75_%": q[.75],
            "P90_%": q[.90], "P99_%": q[.99], "skew": r.skew(), "kurtosis": r.kurt() + 3}


def factor_reg(y: pd.Series, f: pd.DataFrame, cols: list[str]) -> dict:
    d = pd.concat([y.rename("y"), f[cols]], axis=1, join="inner").dropna()
    res = sm.OLS(d.y, sm.add_constant(d[cols])).fit(cov_type="HAC", cov_kwds={"maxlags": NW_LAGS})
    return {"N": len(d), "start": str(d.index.min()), "alpha_%": 100 * res.params["const"],
            "t_alpha": res.tvalues["const"], "adj_R2": res.rsquared_adj,
            **{f"b_{c}": res.params[c] for c in cols}}


def fmt(df: pd.DataFrame, digits=2) -> str:
    return df.to_markdown(floatfmt=f".{digits}f")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--first", default=None)
    ap.add_argument("--last", default=None)
    ap.add_argument("--tag", default="baseline")
    ap.add_argument("--set", nargs="*", default=[], help="override Params, e.g. trigger_sigma=1.5 skip_days=0")
    a = ap.parse_args()

    p = Params()
    for kv in a.set:
        k, v = kv.split("=", 1)
        cur = getattr(p, k)
        setattr(p, k, (v.lower() == "true") if isinstance(cur, bool) else type(cur)(v))
    first, last = a.first or p.first_trading_month, a.last or p.last_trading_month
    out = OUTPUT / a.tag
    out.mkdir(parents=True, exist_ok=True)

    m = pd.read_parquet(PROCESSED / "ff49_sic.parquet")
    lut = np.full(10000, np.nan)
    for r in m.itertuples():
        lut[r.sic_lo:r.sic_hi + 1] = r.ind

    t0 = time.time()
    eng = Engine(load(mmap=False), lut, p)
    print(f"running {first}..{last} [{a.tag}]", flush=True)
    res = eng.run(first, last)
    runtime = time.time() - t0

    cal, trades, pairs, form = res["calendar"], res["trades"], res["pairs"], res["formation"]
    cal.to_csv(out / "calendar_returns.csv")
    res["port_month"].to_csv(out / "port_month.csv", index=False)
    pairs.to_parquet(out / "pairs.parquet", index=False)
    trades.to_parquet(out / "trades.parquet", index=False)
    form.to_csv(out / "formation.csv", index=False)
    (out / "params.json").write_text(json.dumps(p.to_dict(), indent=2, default=list))

    # ---- Table 4 Panel A: event time
    ev = pd.DataFrame({"ours": event_time(trades), "J&W Table 4A": PAPER_T4A})
    # ---- Table 5 Panel A: subperiods (event time)
    sub = {}
    for lab, (s, e) in SUBPERIODS.items():
        t = trades[(trades.signal_date >= s) & (trades.signal_date <= e)]
        st = event_time(t)
        sub[lab] = {"N": st["N"], "mean_%": st.get("mean_%"), "t": st.get("t_clustered"),
                    "pct_converge": st.get("pct_converge"), "J&W mean_%": PAPER_SUB[lab]}
    sub = pd.DataFrame(sub).T

    # ---- Table 4 Panel B: calendar time
    fac = pd.read_parquet(PROCESSED / "factors_monthly.parquet")
    models = {"Model 1 (FF3)": ["mktrf", "smb", "hml"],
              "Model 2 (+UMD, STREV, LTREV)": ["mktrf", "smb", "hml", "umd", "strev", "ltrev"],
              "Model 3 (+PS liq, 1968+)": ["mktrf", "smb", "hml", "umd", "strev", "ltrev", "ps_vwf"]}
    series = {"open_ew (avg of open trades)": "open_ew", "GGR committed": "cc", "GGR employed": "ec"}
    reg = []
    for sname, col in series.items():
        y = cal[col]
        reg.append({"series": sname, "model": "mean", "N": y.notna().sum(), "alpha_%": 100 * y.mean(),
                    "t_alpha": sm.OLS(y.dropna().values, np.ones(y.notna().sum())).fit(
                        cov_type="HAC", cov_kwds={"maxlags": NW_LAGS}).tvalues[0]})
        for mname, cols in models.items():
            reg.append({"series": sname, "model": mname, **factor_reg(y, fac, cols),
                        "J&W alpha_%": PAPER_T4B_ALPHA[mname]})
    reg = pd.DataFrame(reg).set_index(["series", "model"])

    # ---- Table 3-style diagnostics
    firms = pd.concat([pairs[["m0", "permno_a", "ind_a"]].set_axis(["m0", "permno", "ind"], axis=1),
                       pairs[["m0", "permno_b", "ind_b"]].set_axis(["m0", "permno", "ind"], axis=1)])
    diag = pd.DataFrame({
        "ours": {
            "round-trip trades": len(trades),
            "avg eligible stocks per formation": form.n_eligible.mean(),
            "avg NYSE/AMEX common stocks with ME": form.n_listed.mean(),
            "avg trades per pair per 6m period": len(trades) / max(len(pairs), 1),
            "utilities share of pair constituents %": 100 * (firms.ind == UTILITIES_FF49).mean(),
            "cum. price difference at divergence (mean) %": 100 * trades.spread_at_signal.abs().mean(),
            "cum. price difference at divergence (median) %": 100 * trades.spread_at_signal.abs().median(),
            "return difference on divergence day (mean) %": 100 * trades.retdiff_signal_day.mean(),
            "return difference on divergence day (median) %": 100 * trades.retdiff_signal_day.median(),
            "avg trading days held": trades.days_held.mean(),
            "% exits: converged": 100 * (trades.reason == "converged").mean(),
            "% exits: max hold (1 month)": 100 * (trades.reason == "max_hold").mean(),
            "% exits: delisting": 100 * (trades.reason == "delist").mean(),
            "runtime (s)": runtime},
        "J&W": {"round-trip trades": 103386, "utilities share of pair constituents %": 29.14,
                "cum. price difference at divergence (mean) %": 6.68,
                "cum. price difference at divergence (median) %": 6.28,
                "return difference on divergence day (mean) %": 2.84,
                "return difference on divergence day (median) %": 2.29,
                "% exits: converged": 36.2}})

    md = [f"# Pairs trading baseline: {a.tag}", "",
          f"Signals {first} to {last}. Top {p.n_pairs} pairs, {p.trigger_sigma}σ trigger, {p.skip_days}-day skip, "
          f"max hold {p.max_hold_months} month, industry mode = {p.industry_mode}, screen = {p.trade_filter}.", "",
          "## Event-time one-month returns (cf. J&W Table 4 Panel A)", "",
          "t-stat clustered by divergence day.", "", fmt(ev), "",
          "## Subperiods (cf. J&W Table 5 Panel A)", "", fmt(sub), "",
          "## Calendar time (cf. J&W Table 4 Panel B)", "",
          f"Monthly series, Newey-West ({NW_LAGS} lags). J&W do not fully specify how the calendar-time series is "
          "built; `open_ew` is the equal-weighted daily return of all open trades (cash earns 0 when none is open), "
          "compounded monthly. `cc`/`ec` are GGR committed/employed capital over the 6-month windows.", "",
          fmt(reg[["N", "alpha_%", "t_alpha", "adj_R2", "J&W alpha_%"]]), "",
          "## Diagnostics (cf. J&W Table 3)", "", fmt(diag), ""]
    (out / "summary.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
