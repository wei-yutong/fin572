"""J&W (2015) Table 3 (firm and pair characteristics) and Table 5 Panel B (cross-sectional splits).

Prerequisite: python -m pairs.characteristics trades --tag baseline
Usage:  python scripts/table3_5b.py [--tag baseline]
Output: output/tables/table3.md, output/tables/table5b.md

Table 5B (J&W p. 87): "For each year separately, we determine the top and bottom quintile of traded pairs"
by the pair average of the variable. Analyst coverage (1991+) is orthogonalised to size (Hong, Lim and Stein
2000): each year, log(1 + analysts) is regressed on log(ME) across firm observations; a pair is lowly (highly)
covered if both firms are in the bottom (top) quintile of residuals. Newswire coverage (Chan 2003 DJNS counts)
is not available to us; scripts/ravenpack_news.py uses RavenPack instead.
"""
import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import OUTPUT  # noqa: E402
from pairs.regress import pooled, trade_panel  # noqa: E402

PAPER_5B = {  # (first group, second group, difference) as (coef, t)
    "idio": ("High idio vola", "Low idio vola", (1.17, 18.22), (0.74, 12.82), (0.43, 5.12)),
    "cs": ("High bid-ask", "Low bid-ask", (1.09, 18.70), (1.05, 17.49), (0.04, 0.56)),
    "me": ("Small firms", "Large firms", (1.00, 16.62), (0.89, 17.22), (0.11, 1.41)),
    "amihud": ("Low liquidity", "High liquidity", (1.06, 17.92), (0.87, 16.54), (0.19, 2.49)),
    "analyst": ("Few analysts", "Many analysts", (0.47, 3.14), (0.06, 0.32), (0.41, 1.76)),
    "sales": ("Low sales", "High sales", (1.04, 15.43), (0.73, 11.98), (0.31, 3.50)),
    "mktshare": ("Low market share", "High market share", (1.16, 18.81), (0.82, 14.40), (0.34, 4.26)),
}
# which yearly quintile is the "first" group (True = top quintile of the pair average)
FIRST_IS_TOP = {"idio": True, "cs": True, "me": False, "amihud": True, "sales": False, "mktshare": False}


def yearly_quintile_dummy(d: pd.DataFrame, col: str, first_is_top: bool) -> pd.Series:
    pct = d[col].astype("float64").groupby(d.year).rank(pct=True).to_numpy()
    top, bot = pct > 0.8, pct <= 0.2
    return pd.Series(np.select([top, bot], [1.0, 0.0] if first_is_top else [0.0, 1.0], np.nan), index=d.index)


def analyst_dummy(d: pd.DataFrame) -> pd.Series:
    firms = pd.concat([d[["m0", "permno_a", "a_nanalyst", "a_me"]].set_axis(["m0", "permno", "n", "me"], axis=1),
                       d[["m0", "permno_b", "b_nanalyst", "b_me"]].set_axis(["m0", "permno", "n", "me"], axis=1)])
    firms = firms.dropna().drop_duplicates(["m0", "permno"]).reset_index(drop=True)
    firms["year"] = pd.PeriodIndex(firms.m0, freq="M").year
    firms["y"], firms["x"] = np.log1p(firms.n), np.log(firms.me)
    res = []
    for _, g in firms.groupby("year"):
        b = np.polyfit(g.x, g.y, 1)
        r = g.y - np.polyval(b, g.x)
        q = r.rank(pct=True)
        res.append(pd.Series(np.select([q > 0.8, q <= 0.2], [1, -1], 0), index=g.index))
    firms["cov"] = pd.concat(res)
    key = firms.set_index(["m0", "permno"])["cov"]
    ca = key.reindex(pd.MultiIndex.from_arrays([d.m0, d.permno_a])).to_numpy()
    cb = key.reindex(pd.MultiIndex.from_arrays([d.m0, d.permno_b])).to_numpy()
    few = (ca == -1) & (cb == -1)
    many = (ca == 1) & (cb == 1)
    return pd.Series(np.select([few, many], [1.0, 0.0], np.nan), index=d.index)


def table5b(d: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for v, (l1, l2, p1, p2, pd_) in PAPER_5B.items():
        if v == "analyst":
            dummy = analyst_dummy(d)
        else:
            col = "avg_me" if v == "me" else f"avg_{v}"
            dummy = yearly_quintile_dummy(d, col, FIRST_IS_TOP[v])
        x = d.assign(D=dummy).dropna(subset=["D"])
        res = {}
        for lab, val in [(l1, 1.0), (l2, 0.0)]:
            g = x[x.D == val]
            res[lab] = (g.ret_pct.mean(), _clustered_t(g), len(g))
        diff = pooled(x, "D").iloc[0]
        rows.append({"variable": f"{l1} vs {l2}", "N": len(x),
                     "first %": res[l1][0], "t1": res[l1][1], "second %": res[l2][0], "t2": res[l2][1],
                     "diff %": diff.coef, "t diff": diff.t,
                     "J&W first": p1[0], "J&W second": p2[0], "J&W diff": pd_[0], "J&W t diff": pd_[1]})
    return pd.DataFrame(rows).set_index("variable")


def _clustered_t(g: pd.DataFrame) -> float:
    import statsmodels.api as sm
    r = sm.OLS(g.ret_pct.to_numpy(), np.ones(len(g))).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(g.signal_date)[0]})
    return float(r.tvalues[0])


def table3(d: pd.DataFrame) -> pd.DataFrame:
    def firm(v):
        return pd.concat([d[f"a_{v}"], d[f"b_{v}"]])

    pct = {"turn", "idio", "turn_d", "cs_d"}
    rows = []
    paperA = {"size_dec": (8.86, 9), "amihud": (0.06, 0.01), "turn": (0.16, 0.11), "idio": (1.12, 1.06),
              "turn_d": (0.25, 0.08), "cs_d": (0.44, 0.32), "sp500": (0.54, None)}
    paperB = {"size_dec": (1.25, 1), "amihud": (0.06, 0.01), "turn": (0.072, 0.040), "idio": (0.248, 0.20),
              "turn_d": (0.23, 0.08), "cs_d": (0.62, 0.43), "sp500": (0.44, None)}
    names = {"size_dec": "NYSE/AMEX ME decile", "amihud": "Amihud illiquidity", "turn": "Avg daily turnover %",
             "idio": "Idiosyncratic risk %", "turn_d": "Turnover on divergence day %",
             "cs_d": "Bid-ask (CS) on divergence day %", "sp500": "S&P 500 dummy"}
    for v, nm in names.items():
        s = firm(v) * (100 if v in pct else 1)
        rows.append({"panel": "A firm", "variable": nm, "mean": s.mean(), "median": s.median(),
                     "J&W mean": paperA[v][0], "J&W median": paperA[v][1]})
    for v, nm in names.items():
        s = d[f"dif_{v}"] * (100 if v in pct else 1)
        rows.append({"panel": "B pair diff", "variable": nm, "mean": s.mean(), "median": s.median(),
                     "J&W mean": paperB[v][0], "J&W median": paperB[v][1]})
    for col, nm, pm, pmed in [("cum_gap", "Cum. price difference upon divergence %", 6.68, 6.28),
                              ("retdiff_d", "Return difference on divergence day %", 2.84, 2.29)]:
        rows.append({"panel": "B pair", "variable": nm, "mean": 100 * d[col].mean(), "median": 100 * d[col].median(),
                     "J&W mean": pm, "J&W median": pmed})
    inds = pd.concat([d.ind_a, d.ind_b])
    w = inds.value_counts(normalize=True)
    ip = d.indpair.value_counts(normalize=True)
    extra = [("A firm", "No. industry groups", inds.nunique(), 49), ("A firm", "Max industry weight %", 100 * w.iloc[0], 29.14),
             ("A firm", "Industry concentration (HHI)", (w ** 2).sum(), 0.11),
             ("B pair", "No. industry group combinations", d.indpair.nunique(), 931),
             ("B pair", "Max industry-pair weight %", 100 * ip.iloc[0], 15.89),
             ("B pair", "Industry-pair concentration (HHI)", (ip ** 2).sum(), 0.04),
             ("B pair", "No. round-trip trades", len(d), 103386)]
    for pnl, nm, val, pv in extra:
        rows.append({"panel": pnl, "variable": nm, "mean": val, "median": np.nan, "J&W mean": pv, "J&W median": np.nan})
    return pd.DataFrame(rows).set_index(["panel", "variable"])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tag", default="baseline")
    a = ap.parse_args()
    d = trade_panel(a.tag)
    out = OUTPUT / "tables"
    out.mkdir(parents=True, exist_ok=True)
    t3 = table3(d)
    ind_names = pd.read_parquet(Path(__file__).resolve().parents[1] / "data/processed/ff49_sic.parquet") \
        .drop_duplicates("ind").set_index("ind").ind_name
    top_ind = ind_names.get(int(pd.concat([d.ind_a, d.ind_b]).mode()[0]))
    top_pair = d.indpair.mode()[0]
    md = ["# Table 3: firm and pair characteristics", "",
          f"Trades `output/{a.tag}`, 1962-2008. Firm statistics pool both legs of every trade. "
          f"Largest industry: {top_ind}; largest industry pair: {ind_names.get(int(top_pair) // 100)}/"
          f"{ind_names.get(int(top_pair) % 100)} (J&W: Utilities; Utilities/Communication).", "",
          t3.to_markdown(floatfmt=".3f"), ""]
    (out / "table3.md").write_text("\n".join(md))
    print("\n".join(md))

    t5 = table5b(d)
    md = ["# Table 5 Panel B: cross-sectional determinants", "",
          "Yearly (signal year) top vs bottom quintile of the pair average; % per trade, t clustered by divergence "
          "day. Bid-ask = formation-period average Corwin-Schultz spread. Analysts 1991+, orthogonalised to size, "
          "both firms in the same residual quintile. Newswire coverage not available.", "",
          t5.to_markdown(floatfmt=".2f"), ""]
    (out / "table5b.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
