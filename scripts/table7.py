"""J&W (2015) Table 7: investor attention on the divergence day (Panels A, B, C).

Prerequisite: python -m pairs.characteristics trades --tag baseline
Usage:  python scripts/table7.py [--tag baseline]
Output: output/tables/table7.md

Panel A: each dummy is 1 when investors are assumed distracted. Univariate: ret = a + b*D. Multivariate: + market
conditions and Table 3 firm/pair characteristics on the divergence day + year/month/weekday + industry-pair FE.
Panel B: multivariate interaction D x C, C = Table 5B dummies (top vs bottom yearly quintile of pair-average
idiosyncratic volatility; bottom vs top quintile of pair-average industry market share).
Panel C: per federal holiday, share of years in which trades diverging on the last trading day before the holiday
earn a higher mean (median) return than trades diverging on any other day of that year (two-sided binomial test
against 50%); excess probability of convergence = coefficient of a pre-holiday dummy (clustered t).
Google (2004-2008, N = 4,067 in the paper) is not built.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import OUTPUT, PROCESSED  # noqa: E402
from pairs.regress import CALENDAR_FE, CONTROLS, pooled, trade_panel  # noqa: E402

PAPER_A = {  # N, univariate coef (t), multivariate coef (t)
    "Fridays": (103386, 0.02, 0.21, 0.03, 0.30),
    "No. pairs opening": (53274, 0.38, 3.83, 0.11, 1.04),
    "NBER recessions": (103386, 0.90, 8.99, 0.59, 3.32),
    "3Y market return < 0": (103386, 0.55, 5.51, 0.25, 1.49),
    "VIX (1990-2008)": (16507, 0.75, 4.71, 0.60, 3.50),
    "Abs. sentiment (1965-2008)": (96315, 0.97, 12.05, 0.60, 3.60),
}
PAPER_B = {"High idio vola": [-0.21, 0.09, 0.68, 0.45, -0.11, 0.04],
           "Low market share": [-0.12, 0.96, 0.67, 0.02, -0.10, 0.57]}
PAPER_C = {"New Year's Day": (72, 70, 15.77, 3.67), "Washington's Birthday": (61, 46, -0.48, -0.14),
           "Memorial Day": (47, 45, 3.87, 0.94), "Independence Day": (51, 53, 5.61, 1.35),
           "Labor Day": (60, 60, 3.87, 1.14), "Thanksgiving": (61, 55, 0.42, 0.10),
           "Christmas Day": (70, 63, 7.39, 1.68)}
FE = CALENDAR_FE + ["indpair"]


def top_bottom(pct: np.ndarray) -> np.ndarray:
    return np.select([pct > 0.8, pct <= 0.2], [1.0, 0.0], np.nan)


def build_dummies(d: pd.DataFrame) -> pd.DataFrame:
    mkt = pd.read_parquet(PROCESSED / "market_daily.parquet")
    d["Fridays"] = d.friday.astype(float)
    # number of pairs opening per day: full-sample top vs bottom quintile; first six months excluded
    # (J&W p. 91: "no general time trend ... after the first six months of the sample period, which we exclude")
    n_open = d.groupby("signal_date").size()
    n_open = n_open[n_open.index >= "1962-07-01"]
    d["No. pairs opening"] = d.signal_date.map(pd.Series(top_bottom(n_open.rank(pct=True).to_numpy()),
                                                         index=n_open.index))
    d["NBER recessions"] = d.nber
    d["3Y market return < 0"] = d.mkt3y_neg
    v = mkt.vix.dropna()
    d["VIX (1990-2008)"] = d.signal_date.map(pd.Series(top_bottom(v.groupby(v.index.year).rank(pct=True).to_numpy()),
                                                       index=v.index))
    s = mkt.loc["1965-07":"2008-12", "abs_sent"].dropna()
    cut = s.groupby(s.index.to_period("M")).first().quantile(0.8)
    d["Abs. sentiment (1965-2008)"] = np.where(d.abs_sent.isna(), np.nan, (d.abs_sent > cut).astype(float))
    return d


def panel_a(d):
    rows = []
    for v, (pn, pu, put, pm, pmt) in PAPER_A.items():
        u = pooled(d, v).iloc[0]
        # Friday is collinear with day-of-week dummies: drop them for that regression (ours; J&W silent)
        fe_v = [f for f in FE if not (v == "Fridays" and f == "weekday")]
        m = pooled(d, v, controls=CONTROLS, fe=fe_v).iloc[0]
        rows.append({"dummy": v, "N": int(u.N), "J&W N": pn, "univ": u.coef, "t": u.t, "J&W univ": pu, "J&W t": put,
                     "multiv": m.coef, "t ": m.t, "J&W multiv": pm, "J&W t ": pmt, "adj R2": m.adj_R2})
    return pd.DataFrame(rows).set_index("dummy")


def panel_b(d):
    pct = lambda c: d[c].astype(float).groupby(d.year).rank(pct=True).to_numpy()  # noqa: E731
    chars = {"High idio vola": top_bottom(pct("avg_idio")),
             "Low market share": 1 - top_bottom(pct("avg_mktshare"))}
    rows = []
    for cname, C in chars.items():
        row = {"characteristic": cname}
        for i, v in enumerate(PAPER_A):
            x = d.assign(C=C, DxC=d[v] * C)
            fe_v = [f for f in FE if not (v == "Fridays" and f == "weekday")]
            r = pooled(x, ["DxC", v, "C"], controls=CONTROLS, fe=fe_v).loc["DxC"]
            row[v] = f"{r.coef:.2f} ({r.t:.2f})"
            row[f"J&W {v.split(' (')[0]}"] = PAPER_B[cname][i]
        rows.append(row)
    return pd.DataFrame(rows).set_index("characteristic").T


def holiday_of(closed: pd.Timestamp) -> str | None:
    m, dd, wd = closed.month, closed.day, closed.weekday()
    if (m == 1 and dd <= 2) or (m == 12 and dd == 31):
        return "New Year's Day"
    if m == 2 and 15 <= dd <= 23 and dd != 12:
        return "Washington's Birthday"
    if m == 5 and dd >= 25:
        return "Memorial Day"
    if m == 7 and 3 <= dd <= 5:
        return "Independence Day"
    if m == 9 and dd <= 7 and wd == 0:
        return "Labor Day"
    if m == 11 and wd == 3 and 22 <= dd <= 28:
        return "Thanksgiving"
    if m == 12 and 24 <= dd <= 26:
        return "Christmas Day"
    return None   # Good Friday, Lincoln's Birthday, election days, special closures


def preholiday_map() -> pd.Series:
    mkt = pd.read_parquet(PROCESSED / "market_daily.parquet")
    days = mkt.index
    out = {}
    for t0, t1 in zip(days[:-1], days[1:]):
        closed = pd.bdate_range(t0 + pd.Timedelta(days=1), t1 - pd.Timedelta(days=1))
        hs = {h for c in closed if (h := holiday_of(c))}
        if len(hs) == 1:
            out[t0] = hs.pop()
    # J&W p. 93: New Year's = "pairs opening on the last trading day of the year", also when Jan 1 is a weekend
    s = pd.Series(out)
    s = s[s != "New Year's Day"]
    last = pd.Series(days, index=days).groupby(days.year).max()
    return pd.concat([s, pd.Series("New Year's Day", index=pd.DatetimeIndex(last.values))]).sort_index()


def panel_c(d):
    d = d.copy()
    d["holiday"] = d.signal_date.map(preholiday_map())
    d["conv"] = 100 * (d.reason == "converged").astype(float)
    rows = []
    for h, (pm, pmed, pex, pext) in PAPER_C.items():
        win_mean, win_med, n_years = 0, 0, 0
        for y, g in d.groupby("year"):
            pre = g[g.holiday == h].ret_pct
            rest = g[g.holiday != h].ret_pct
            if len(pre) == 0:
                continue
            n_years += 1
            win_mean += pre.mean() > rest.mean()
            win_med += pre.median() > rest.median()
        ex = pooled(d.assign(D=(d.holiday == h).astype(float)), "D", y="conv").iloc[0]
        rows.append({"holiday": h, "years": n_years,
                     "mean % years": 100 * win_mean / n_years, "p": binomtest(win_mean, n_years).pvalue,
                     "median % years": 100 * win_med / n_years, "p ": binomtest(win_med, n_years).pvalue,
                     "excess P(conv) pp": ex.coef, "t": ex.t,
                     "J&W mean %": pm, "J&W median %": pmed, "J&W excess": pex, "J&W t": pext})
    base = d.loc[d.holiday.isna(), "conv"].mean()
    return pd.DataFrame(rows).set_index("holiday"), base


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="baseline")
    a = ap.parse_args()
    d = build_dummies(trade_panel(a.tag))
    tA, tB = panel_a(d), panel_b(d)
    tC, base = panel_c(d)
    out = OUTPUT / "tables"
    out.mkdir(parents=True, exist_ok=True)
    md = ["# Table 7: limited attention on the divergence day", "",
          f"Trades `output/{a.tag}`, signals 1962-2008. % per trade; t clustered by divergence day. Multivariate: "
          "market return and its square, market turnover, SMB/HML/UMD/STREV on the divergence day; Table 3 firm and "
          "pair characteristics; year, month, weekday and FF49 industry-pair FE (the Friday regression drops the "
          "day-of-week dummies, which are collinear with it). Google proxy not built.", "",
          "## Panel A", "", tA.to_markdown(floatfmt=".2f"), "",
          "## Panel B: interaction D x characteristic (multivariate)", "", tB.to_markdown(), "",
          f"## Panel C: pre-holiday divergence (baseline convergence on other days: {base:.1f}%)", "",
          tC.to_markdown(floatfmt=".2f"), ""]
    (out / "table7.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
