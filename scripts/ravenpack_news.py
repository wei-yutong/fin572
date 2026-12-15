"""Newswire tests of J&W (2015) Tables 5B and 6 with RavenPack (2000+), our labelled substitute for Chan's
(2003) Dow Jones News Service data (judgment call 34; definitions in pairs/ravenpack.py).

Prerequisites: python -m pairs.ravenpack pull; python -m pairs.ravenpack build;
               python -m pairs.characteristics trades --tag baseline / --tag oos
Usage:  python scripts/ravenpack_news.py
Output: output/final/ravenpack.md

Samples: in-sample trades 2000-2008 (`output/baseline`), out-of-sample 2009-2024 (`output/oos`), pooled.
Table 6A/B: newswire dummy = >= 1 article about either pair firm on the divergence day.
Table 6C: firm-specific news = earnings, dividend or newswire article (J&W's three firm-news types).
Table 5B: per firm, log(1 + articles over the 12 formation months), regressed on log ME each year; a pair is
lowly (highly) covered if both firms are in the bottom (top) residual quintile (J&W fn. 6).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import OUTPUT, PROCESSED  # noqa: E402
from pairs.regress import CONTROLS, pooled, trade_panel  # noqa: E402
from scripts.table3_5b import analyst_dummy  # noqa: E402
from scripts.table6 import FE, add_news, event_days  # noqa: E402

OUT = OUTPUT / "final"


def load() -> dict:
    d = {"2000–2008": trade_panel("baseline", "2000-01-01", "2008-12-31"),
         "2009–2024": trade_panel("oos", "2009-01-01", "2024-12-31")}
    common = list(set(d["2000–2008"].columns) & set(d["2009–2024"].columns))
    d["2000–2024"] = pd.concat([d["2000–2008"][common], d["2009–2024"][common]], ignore_index=True)
    return {k: add_rp(add_news(v.reset_index(drop=True))) for k, v in d.items()}


def add_rp(d: pd.DataFrame) -> pd.DataFrame:
    n = pd.read_parquet(PROCESSED / "rp_news.parquet")
    for col, name in [("n_articles", "newswire"), ("n_any", "any_story")]:
        s = n.loc[n[col] > 0].set_index(["permno", "date"]).index
        a = pd.MultiIndex.from_arrays([d.permno_a.astype("int64"), d.signal_date]).isin(s)
        b = pd.MultiIndex.from_arrays([d.permno_b.astype("int64"), d.signal_date]).isin(s)
        d[name] = (a | b).astype(float)
    d["newswire_ex_earn_div"] = np.where((d.earnings.fillna(0) + d.dividend) > 0, np.nan, d.newswire)
    firm = (d.earnings.fillna(0) + d.dividend + d.newswire) > 0
    d["common_vs_firm_rp"] = np.select([(d.macro == 1) & ~firm, (d.macro == 0) & firm], [1.0, 0.0], np.nan)
    # formation-window article counts (12 months before m0), for Table 5B coverage
    n["month"] = n.date.dt.to_period("M")
    pm = n.groupby(["permno", "month"]).n_articles.sum().astype(float).unstack(fill_value=0.0)
    full = pd.period_range(pm.columns.min(), pm.columns.max(), freq="M")
    roll = pm.reindex(columns=full, fill_value=0.0).T.rolling(12).sum().shift(1).T   # months m0-12 .. m0-1
    m0 = pd.PeriodIndex(d.m0, freq="M")
    ok = m0 >= pd.Period("2001-01", "M")                    # full 12-month window inside RavenPack (2000+)
    st = roll.stack()
    for leg in "ab":
        v = st.reindex(pd.MultiIndex.from_arrays([d[f"permno_{leg}"].astype("int64"), m0])).to_numpy()
        v = np.where(np.isnan(v), 0.0, v)                     # no linked article in the window = 0
        d[f"{leg}_articles"] = np.where(ok, v, np.nan)
    return d


def coverage_dummy(d: pd.DataFrame) -> pd.Series:
    """1 = both firms lowly covered, 0 = both highly covered (size-orthogonalised, yearly quintiles)."""
    x = d.assign(a_nanalyst=d.a_articles, b_nanalyst=d.b_articles)
    return analyst_dummy(x)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    data = load()
    # --- validation: share of earnings announcement days of pair firms with an article that day
    earn, _, _ = event_days()
    n = pd.read_parquet(PROCESSED / "rp_news.parquet")
    art = set(zip(n.loc[n.n_articles > 0, "permno"], n.loc[n.n_articles > 0, "date"]))
    firms = set(data["2000–2024"].permno_a) | set(data["2000–2024"].permno_b)
    ev = [(p, t) for p, t in earn if p in firms and pd.Timestamp("2000-01-01") <= t <= pd.Timestamp("2024-12-31")]
    hit = np.mean([(p, t) in art for p, t in ev])
    base_rate = n[n.permno.isin(firms)].shape[0] / (len(firms) * 252 * 25)

    # --- Table 6 A/B
    rows = []
    for per, d in data.items():
        for v, lab in [("newswire", "newswire article"), ("any_story", "any story incl. press releases"),
                       ("newswire_ex_earn_div", "newswire, no earnings/dividend that day"),
                       ("earnings", "earnings (for comparison)")]:
            x = d.dropna(subset=[v])
            u = pooled(d, v).iloc[0]
            m = pooled(d, v, controls=CONTROLS, fe=FE).iloc[0]
            rows.append({"sample": per, "news dummy": lab, "N": int(u.N), "share with news %": 100 * x[v].mean(),
                         "univ": u.coef, "t": u.t, "constant": x.loc[x[v] == 0, "ret_pct"].mean(),
                         "multiv": m.coef, "t ": m.t})
    tA = pd.DataFrame(rows).set_index(["sample", "news dummy"])

    # --- Table 6 C
    rows = []
    for per, d in data.items():
        for v, lab in [("common_vs_firm", "firm news = earnings or dividend"),
                       ("common_vs_firm_rp", "firm news = earnings, dividend or newswire")]:
            u = pooled(d, v).iloc[0]
            m = pooled(d, v, controls=CONTROLS, fe=FE).iloc[0]
            rows.append({"sample": per, "definition": lab, "N": int(u.N), "univ": u.coef, "t": u.t,
                         "multiv": m.coef, "t ": m.t})
    tC = pd.DataFrame(rows).set_index(["sample", "definition"])

    # --- Table 5B newswire coverage
    rows = []
    for per, d in data.items():
        x = d.assign(D=coverage_dummy(d)).dropna(subset=["D"])
        lo, hi = x[x.D == 1], x[x.D == 0]
        u = pooled(x, "D").iloc[0]
        rows.append({"sample": per, "N": len(x), "low coverage %": lo.ret_pct.mean(), "N low": len(lo),
                     "high coverage %": hi.ret_pct.mean(), "N high": len(hi), "diff %": u.coef, "t diff": u.t})
    t5 = pd.DataFrame(rows).set_index("sample")

    md = ["# Newswire tests with RavenPack (2000–2024)", "",
          "Substitute for J&W's Dow Jones News Service data (Chan 2003, 1980–2000), which we do not have. "
          "RavenPack Dow Jones edition: stories about U.S. firms with relevance ≥ 90; *articles* = full articles and "
          "news flashes from Dow Jones Newswires, WSJ and Barron's (no press releases, tables or SEC-filing notices). "
          "Stories at/after 16:00 New York time count for the next trading day. Linked to 94–96% of pair legs. "
          "One-month event-time returns, % per trade; t clustered by divergence day. Multivariate = Table 6 controls "
          "(market conditions, Table 3 characteristics, year/month/weekday and industry-pair FE).", "",
          f"Check: {100 * hit:.0f}% of Compustat earnings dates of our pair firms have a linked article the same "
          f"trading day (vs {100 * base_rate:.0f}% of an average firm-day).", "",
          "## Table 6 Panels A/B: news on the divergence day", "",
          "J&W (1980–2000, N = 45,871): newswire dummy −0.36 (t −2.26) univariate, −0.13 (−0.84) multivariate; "
          "constant 0.80.", "", tA.to_markdown(floatfmt=".2f"), "",
          "## Table 6 Panel C: common (macro only) vs firm-specific news", "",
          "J&W (1964–2008, N = 19,207): 0.65 (4.61) univariate, 0.45 (2.81) multivariate.", "",
          tC.to_markdown(floatfmt=".2f"), "",
          "## Table 5 Panel B: newswire coverage", "",
          "Articles over the 12 formation months (trades from 2001-01, so the window is inside RavenPack); "
          "J&W fn. 6 procedure. J&W (1991–2008): few articles 0.73% (t 5.32), many articles 0.06% (0.23), "
          "difference 0.67 (2.36).", "", t5.to_markdown(floatfmt=".2f"), ""]
    (OUT / "ravenpack.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
