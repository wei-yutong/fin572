"""J&W (2015) Table 8: time-varying limits to arbitrage on the divergence day.

Prerequisites: python -m pairs.market_spread; python -m pairs.conditioning; python -m pairs.characteristics trades
Usage:  python scripts/table8.py [--tag baseline]
Output: output/tables/table8.md

Panel A: proxies standardised (zero mean, unit variance over the regression sample of trades), univariate and
multivariate. First principal component of the seven proxies on 1990-2005 daily data (sign: loads positively
on VIX), then standardised.
Panel B: for each year, daily levels sorted into quintiles; dummy = 1 (0) for the top (bottom) quintile.
Aggregate measure (ours; J&W do not define it): daily mean of the available proxies' z-scores, then yearly
quintiles. Hasbrouck's estimates are annual, so no within-year sort is possible for that proxy.
Substitutes: LIBOR = 3-month Eurodollar deposit rate (FRED DED3); Hasbrouck = annual cross-sectional mean of
his Gibbs effective-cost estimates (not his monthly common factor).
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import OUTPUT, PROCESSED  # noqa: E402
from pairs.regress import CALENDAR_FE, CONTROLS, pooled, trade_panel  # noqa: E402

FE = CALENDAR_FE + ["indpair"]
PROXIES = {  # column, sample, paper A (N, univ, t, multiv, t), paper B (N, univ, t, multiv, t)
    "VIX": ("vix", ("1990", "2008"), (39537, 0.24, 3.49, 0.36, 3.44), (16507, 0.75, 4.71, 0.60, 3.50)),
    "Bid-ask spread": ("cs_mkt", ("1962", "2008"), (103386, 0.30, 4.51, 0.66, 4.51), (43048, 0.45, 4.37, 0.36, 3.60)),
    "Moody's spread": ("baa_aaa", ("1986", "2008"), (48333, 0.31, 4.88, 0.28, 2.39), (20093, 0.51, 3.45, 0.51, 3.37)),
    "Libor": ("libor", ("1986", "2008"), (48333, 0.08, 1.72, 0.23, 1.15), (20716, 0.13, 0.87, 0.23, 1.57)),
    "TED spread": ("ted", ("1986", "2008"), (48333, 0.27, 4.13, 0.47, 4.55), (19423, 0.63, 4.23, 0.43, 2.52)),
    "Hu-Pan-Wang": ("hpw_noise", ("1987", "2008"), (43048, 0.22, 3.32, -0.00, -0.02), (18130, 0.20, 1.29, 0.02, 0.11)),
    "Hasbrouck": ("hasbrouck", ("1962", "2005"), (96680, 0.33, 5.86, 0.22, 4.29), (39945, 0.62, 5.88, 0.45, 4.23)),
}
PAPER_PC = (32405, 0.24, 3.95, 0.41, 3.63)
PAPER_AGG = (80905, 0.68, 7.89, 0.52, 6.16)


def daily_proxies() -> pd.DataFrame:
    mkt = pd.read_parquet(PROCESSED / "market_daily.parquet").loc["1962":"2008"]
    cols = [c for c, *_ in PROXIES.values()]
    X = mkt[cols].astype("float64")
    Z = X.loc["1990":"2005"].dropna()
    Zs = (Z - Z.mean()) / Z.std()
    w, v = np.linalg.eigh(np.cov(Zs.to_numpy().T))
    pc = v[:, -1] * np.sign(v[cols.index("vix"), -1])
    out = X.copy()
    out["pc1"] = ((X - Z.mean()) / Z.std()) @ pc
    out.loc[(out.index < "1990-01-01") | (out.index > "2005-12-31"), "pc1"] = np.nan
    zfull = (X - X.mean()) / X.std()
    out["aggregate"] = zfull.drop(columns="hasbrouck").mean(axis=1, skipna=True)
    out.attrs["pc_loadings"] = pd.Series(pc, index=cols)
    out.attrs["pc_var_share"] = w[-1] / w.sum()
    return out


def yearly_top_bottom(s: pd.Series) -> pd.Series:
    s = s.dropna()
    pct = s.groupby(s.index.year).rank(pct=True)
    return pd.Series(np.select([pct > 0.8, pct <= 0.2], [1.0, 0.0], np.nan), index=s.index)


def run(d, col, sample, standardise):
    x = d[(d.signal_date >= f"{sample[0]}-01-01") & (d.signal_date <= f"{sample[1]}-12-31")].dropna(subset=[col]).copy()
    if standardise:
        x[col] = (x[col] - x[col].mean()) / x[col].std()
    u = pooled(x, col).iloc[0]
    m = pooled(x, col, controls=CONTROLS, fe=FE).iloc[0]
    if not np.isfinite(m.t):   # an annual proxy is fully absorbed by the year dummies
        m = m.copy()
        m["coef"] = m["t"] = np.nan
    return {"N": int(u.N), "univ": u.coef, "t": u.t, "multiv": m.coef, "t ": m.t, "adj R2": m.adj_R2}


def compute(tag: str = "baseline") -> dict:
    d = trade_panel(tag)
    P = daily_proxies()
    for c in P.columns:
        d[f"lvl_{c}"] = d.signal_date.map(P[c])
        if c != "hasbrouck":
            d[f"q_{c}"] = d.signal_date.map(yearly_top_bottom(P[c]))

    rowsA, rowsB = [], []
    for name, (col, sample, pa, pb) in PROXIES.items():
        rowsA.append({"proxy": name, "sample": "-".join(sample), **run(d, f"lvl_{col}", sample, True),
                      "J&W N": pa[0], "J&W univ": pa[1], "J&W t": pa[2], "J&W multiv": pa[3], "J&W t ": pa[4]})
        rB = run(d, f"q_{col}", sample, False) if col != "hasbrouck" else {"N": "n/a (annual data)"}
        rowsB.append({"proxy": name, "sample": "-".join(sample), **rB,
                      "J&W N": pb[0], "J&W univ": pb[1], "J&W t": pb[2], "J&W multiv": pb[3], "J&W t ": pb[4]})
    rowsA.append({"proxy": "First principal component", "sample": "1990-2005",
                  **run(d, "lvl_pc1", ("1990", "2005"), True), "J&W N": PAPER_PC[0], "J&W univ": PAPER_PC[1],
                  "J&W t": PAPER_PC[2], "J&W multiv": PAPER_PC[3], "J&W t ": PAPER_PC[4]})
    rowsB.append({"proxy": "Aggregate measure", "sample": "1962-2008",
                  **run(d, "q_aggregate", ("1962", "2008"), False), "J&W N": PAPER_AGG[0], "J&W univ": PAPER_AGG[1],
                  "J&W t": PAPER_AGG[2], "J&W multiv": PAPER_AGG[3], "J&W t ": PAPER_AGG[4]})
    tA, tB = pd.DataFrame(rowsA).set_index("proxy"), pd.DataFrame(rowsB).set_index("proxy")
    return {"A": tA, "B": tB, "loadings": P.attrs["pc_loadings"], "pc_share": P.attrs["pc_var_share"]}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="baseline")
    a = ap.parse_args()
    r = compute(a.tag)
    tA, tB = r["A"], r["B"]
    load = r["loadings"].round(2).to_dict()
    md = ["# Table 8: time-varying limits to arbitrage on the divergence day", "",
          f"Trades `output/{a.tag}`; % per trade; t clustered by divergence day. Multivariate: market conditions, "
          "Table 3 characteristics, year/month/weekday and industry-pair FE. LIBOR = 3m Eurodollar deposit rate "
          "(FRED DED3). Hasbrouck = annual mean of his Gibbs effective-cost estimates. Bid-ask = daily mean two-day "
          "Corwin-Schultz spread, NYSE/AMEX/Nasdaq common stocks, lagged ME > NYSE 10th percentile, lagged price >= $5.",
          "", "## Panel A: standardised levels", "", tA.to_markdown(floatfmt=".2f"), "",
          f"PC1 loadings: {load}; share of variance {r['pc_share']:.0%}. Hasbrouck multivariate: the "
          "annual proxy is collinear with the year dummies, so it is not identified.", "",
          "## Panel B: yearly quintile dummies (top = 1, bottom = 0)", "", tB.to_markdown(floatfmt=".2f"), ""]
    (OUTPUT / "tables" / "table8.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
