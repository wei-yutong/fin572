"""J&W (2015) Table 6: firm-specific vs common news on the divergence day.

Prerequisites: python -m pairs.characteristics trades; python -m pairs.macro_calendar
Usage:  python scripts/table6.py [--tag baseline]
Output: output/tables/table6.md

News dummies (1 if the event falls on the divergence day for either pair firm):
  earnings   Compustat fundq report date (rdq), via the CCM link; sample 1971-2008
  dividend   CRSP declaration date (dsedist.dclrdt, ordinary cash dividends distcd 1xxx); 1962-2008
  newswire   Chan (2003) Dow Jones counts: not available (RavenPack substitute in scripts/ravenpack_news.py)
  macro      CPI, PPI, employment report or scheduled FOMC decision (pairs.macro_calendar); 1964-2008
Panel C: trades with news on the divergence day; 1 = macro news but no firm news, 0 = firm news but no macro.
Panel D: Panel C split at the median of common analyst coverage (1991+), average idiosyncratic volatility,
and average forecast dispersion (1991+).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import DATA, OUTPUT, PROCESSED  # noqa: E402
from pairs.regress import CALENDAR_FE, CONTROLS, pooled, trade_panel  # noqa: E402

FE = CALENDAR_FE + ["indpair"]
PAPER_A = {"earnings": (80701, -0.80, -5.20, 0.88, -0.53, -3.36), "dividend": (103386, -0.26, -1.80, 0.98, -0.22, -1.52),
           "newswire": (45871, -0.36, -2.26, 0.80, -0.13, -0.84), "macro": (99955, 0.09, 0.86, 0.97, 0.19, 1.79)}
SAMPLE = {"earnings": "1971", "dividend": "1962", "macro": "1964"}


def event_days() -> dict:
    q = pd.read_parquet(DATA / "wrds" / "fundq_rdq.parquet")
    lk = pd.read_parquet(DATA / "wrds" / "ccm_link.parquet")
    lk["linkenddt"] = lk.linkenddt.fillna(pd.Timestamp("2099-12-31"))
    e = q.merge(lk, on="gvkey")
    e = e[(e.rdq >= e.linkdt) & (e.rdq <= e.linkenddt)]
    earn = set(zip(e.permno.astype(int), e.rdq.astype("datetime64[ns]")))
    dv = pd.read_parquet(DATA / "wrds" / "dsedist.parquet").dropna(subset=["dclrdt"])
    div = set(zip(dv.permno.astype(int), dv.dclrdt.astype("datetime64[ns]")))
    m = pd.read_parquet(PROCESSED / "macro_days.parquet")
    return earn, div, set(m.loc[m.macro == 1, "date"])


def add_news(d: pd.DataFrame) -> pd.DataFrame:
    earn, div, macro = event_days()
    sd = d.signal_date.to_numpy()
    for name, s in [("earnings", earn), ("dividend", div)]:
        a = np.fromiter(((p, t) in s for p, t in zip(d.permno_a.to_numpy(), sd)), bool, len(d))
        b = np.fromiter(((p, t) in s for p, t in zip(d.permno_b.to_numpy(), sd)), bool, len(d))
        d[name] = (a | b).astype(float)
    d["macro"] = d.signal_date.isin(macro).astype(float)
    for k, y in SAMPLE.items():
        d.loc[d.signal_date < f"{y}-01-01", k] = np.nan
    firm = (d.earnings.fillna(0) + d.dividend) > 0
    d["common_vs_firm"] = np.select([(d.macro == 1) & ~firm, (d.macro == 0) & firm], [1.0, 0.0], np.nan)
    d.loc[d.signal_date < "1964-01-01", "common_vs_firm"] = np.nan
    return d


def compute(tag: str = "baseline") -> dict:
    d = add_news(trade_panel(tag))

    rows = []
    for k, (pn, pu, pt, pc, pm, pmt) in PAPER_A.items():
        if k not in d:
            rows.append({"news": k, "N": "n/a", "J&W N": pn, "J&W univ": pu, "J&W t": pt, "J&W multiv": pm,
                         "J&W t ": pmt})
            continue
        u = pooled(d, k)
        x = d.dropna(subset=[k])
        const = x.loc[x[k] == 0, "ret_pct"].mean()
        m = pooled(d, k, controls=CONTROLS, fe=FE).iloc[0]
        rows.append({"news": k, "N": int(u.N.iloc[0]), "share with news %": 100 * x[k].mean(),
                     "univ": u.coef.iloc[0], "t": u.t.iloc[0], "constant": const,
                     "multiv": m.coef, "t ": m.t, "adj R2": m.adj_R2,
                     "J&W N": pn, "J&W univ": pu, "J&W t": pt, "J&W const": pc, "J&W multiv": pm, "J&W t ": pmt})
    tA = pd.DataFrame(rows).set_index("news")

    c_u = pooled(d, "common_vs_firm").iloc[0]
    c_m = pooled(d, "common_vs_firm", controls=CONTROLS, fe=FE).iloc[0]
    tC = pd.DataFrame([{"N": int(c_u.N), "univ": c_u.coef, "t": c_u.t, "multiv": c_m.coef, "t ": c_m.t,
                        "J&W N": 19207, "J&W univ": 0.65, "J&W t": 4.61, "J&W multiv": 0.45, "J&W t ": 2.81}],
                      index=["common vs firm-specific news"])

    sub = d.dropna(subset=["common_vs_firm"])
    rowsD = []
    paperD = {"common_analysts": ((0.61, 2.21, 0.63, 1.86), (0.23, 1.09, -0.15, -0.61), "Low", "High"),
              "avg_idio": ((0.72, 3.25, 0.65, 2.46), (0.55, 3.36, 0.32, 1.72), "High", "Low"),
              "avg_disp": ((0.72, 2.87, 0.69, 2.41), (0.57, 2.73, 0.35, 1.40), "High", "Low")}
    for v, (p_first, p_second, lab1, lab2) in paperD.items():
        s = sub.dropna(subset=[v])
        med = s[v].median()
        # J&W order: the group where the effect should be stronger comes first
        first = s[v] <= med if lab1 == "Low" else s[v] > med
        for lab, g, pv in [(lab1, s[first], p_first), (lab2, s[~first], p_second)]:
            u = pooled(g, "common_vs_firm").iloc[0]
            m = pooled(g, "common_vs_firm", controls=CONTROLS, fe=FE).iloc[0]
            rowsD.append({"split": f"{lab} {v}", "N": int(u.N), "univ": u.coef, "t": u.t, "multiv": m.coef,
                          "t ": m.t, "J&W univ": pv[0], "J&W t": pv[1], "J&W multiv": pv[2], "J&W t ": pv[3]})
    tD = pd.DataFrame(rowsD).set_index("split")
    return {"A": tA, "C": tC, "D": tD}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="baseline")
    a = ap.parse_args()
    r = compute(a.tag)
    tA, tC, tD = r["A"], r["C"], r["D"]
    out = OUTPUT / "tables"
    md = ["# Table 6: firm-specific vs common news on the divergence day", "",
          f"Trades `output/{a.tag}`, 1962-2008; % per trade; t clustered by divergence day. Multivariate: market "
          "conditions, Table 3 firm/pair characteristics, year/month/weekday and industry-pair FE. "
          "Newswire (Chan 2003 DJNS) not available, so firm-specific news in Panels C-D = earnings or dividends only. "
          "PPI dates start 1978 (ALFRED).", "",
          "## Panels A and B", "", tA.to_markdown(floatfmt=".2f"), "",
          "## Panel C", "", tC.to_markdown(floatfmt=".2f"), "",
          "## Panel D (median splits within the Panel C sample)", "", tD.to_markdown(floatfmt=".2f"), ""]
    (out / "table6.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
