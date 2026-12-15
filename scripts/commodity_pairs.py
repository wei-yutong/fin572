"""Which commodity pairs does the distance method choose, and why do they lose money while the economically linked
spreads earn about zero?

Prerequisite: python scripts/commodities.py   (writes output/final/cmdty_dist10, cmdty_fundamental)
Usage:  python scripts/commodity_pairs.py
Output: output/final/commodity_pairs.md

Descriptive only, from the existing trade lists (no new trading runs):
  A. the distance top-10 pairs ranked by how often they are selected, with their trade returns;
  B. distance pairs with and without an economic link vs. the fixed set of linked spreads: formation-period return
     correlation, spread sigma, convergence, and the trade return split into its long leg (the contract that fell)
     and short leg (the contract that rose);
  C. distance trades by tercile of the pair's formation-period return correlation.
Leg returns compound daily excess returns from the day after entry to the exit day; long minus short reproduces
the engine's trade return exactly. "Against 12m momentum" = the long leg had the lower return over the 250 trading
days to the divergence day.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.commodity_engine import FUNDAMENTAL  # noqa: E402
from pairs.config import OUTPUT, PROCESSED  # noqa: E402

FIN = OUTPUT / "final"
LINK = {frozenset((a, b)): lab for a, b, lab in FUNDAMENTAL}


def ev(t: pd.DataFrame) -> tuple[float, float]:
    if len(t) < 10:
        return 100 * t.ret.mean(), np.nan
    r = sm.OLS(100 * t.ret.to_numpy(), np.ones(len(t))).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(t.signal_date)[0]})
    return float(r.params[0]), float(r.tvalues[0])


def main():
    long = pd.read_parquet(PROCESSED / "cmdty_long.parquet")
    meta = pd.read_parquet(PROCESSED / "cmdty_meta.parquet").set_index("root")
    R = long.pivot_table(index="date", columns="root", values="ret").sort_index()
    cum = np.log1p(R.fillna(0)).cumsum()          # log cumulative excess return, for leg and trailing returns
    name = meta.name.to_dict()
    sector = meta.sector.to_dict()

    # formation-period correlation of daily returns: portfolio m0 (first trading month) is formed from months
    # [m0-12, m0-1] (pairs/commodity_engine.py), so the window ends the month before m0.
    corr = {}
    for m0 in pd.read_parquet(FIN / "cmdty_dist10" / "formation.parquet").m0.unique():
        p0 = pd.Period(m0, "M")
        corr[m0] = R.loc[str(p0 - 12):str(p0 - 1)].corr(min_periods=150)

    def prep(tag):
        pr = pd.read_parquet(FIN / f"cmdty_{tag}" / "pairs.parquet")
        tr = pd.read_parquet(FIN / f"cmdty_{tag}" / "trades.parquet")
        for x in (pr, tr):
            x["key"] = [frozenset(k) for k in zip(x.root_a, x.root_b)]
            x["link"] = x.key.map(LINK).notna()
            x["corr"] = [corr[m].at[a, b] for m, a, b in zip(x.m0, x.root_a, x.root_b)]
        lo = np.where(tr.direction == 1, tr.root_a, tr.root_b)   # long leg = the contract that fell
        sh = np.where(tr.direction == 1, tr.root_b, tr.root_a)
        c = cum.stack()
        get = lambda roots, dates: c.reindex(pd.MultiIndex.from_arrays([dates, roots])).to_numpy()  # noqa: E731
        tr["long_leg"] = np.expm1(get(lo, tr.exit_date) - get(lo, tr.entry_date))
        tr["short_leg"] = np.expm1(get(sh, tr.exit_date) - get(sh, tr.entry_date))
        past = cum.shift(250).stack()
        getp = lambda roots, dates: (get(roots, dates)  # noqa: E731
                                     - past.reindex(pd.MultiIndex.from_arrays([dates, roots])).to_numpy())
        tr["against_mom"] = (getp(lo, tr.signal_date) < getp(sh, tr.signal_date)).astype(float)
        assert np.allclose(tr.long_leg - tr.short_leg, tr.ret, atol=1e-9), "leg split does not match engine"
        return pr, tr

    pr, tr = prep("dist10")
    _, tf = prep("fundamental")
    n_form = pr.m0.nunique()

    def label(k):
        a, b = sorted(k, key=lambda r: name[r])
        return f"{name[a]} – {name[b]}"

    # ---------------- A. most frequently selected distance pairs
    rows = []
    for k, g in pr.groupby("key"):
        t = tr[tr.key == k]
        m, tt = ev(t)
        a, b = tuple(k)
        rows.append({"pair": label(k), "sectors": "/".join(sorted({sector[a], sector[b]})),
                     "economic link": LINK.get(k, ""), "formations": len(g),
                     "% of formations": 100 * len(g) / n_form, "trades": len(t), "mean %": m, "t": tt,
                     "% conv": 100 * (t.reason == "converged").mean() if len(t) else np.nan,
                     "corr": g["corr"].mean()})
    A = pd.DataFrame(rows).sort_values("formations", ascending=False).set_index("pair")
    top = A.head(15)
    rest = tr[~tr.key.isin([k for k in pr.key.unique() if label(k) in top.index])]
    m, tt = ev(rest)
    other = pd.DataFrame([{"sectors": "", "economic link": "", "formations": A.formations.iloc[15:].sum(),
                           "% of formations": np.nan, "trades": len(rest), "mean %": m, "t": tt,
                           "% conv": 100 * (rest.reason == "converged").mean(),
                           "corr": pr[~pr.key.map(label).isin(top.index)]["corr"].mean()}],
                         index=[f"All other pairs ({len(A) - 15})"])
    A_out = pd.concat([top, other])

    # ---------------- B. group comparison
    def group(t, p):
        m, tt = ev(t)
        return {"pairs selected": len(p), "trades": len(t), "mean %": m, "t": tt,
                "% conv": 100 * (t.reason == "converged").mean(), "corr": p["corr"].mean(),
                "spread sigma %": 100 * p.sigma.mean(), "same sector %": 100 * (t.ind_a == t.ind_b).mean(),
                "long leg %": 100 * t.long_leg.mean(), "short leg %": 100 * t.short_leg.mean(),
                "against 12m mom. %": 100 * t.against_mom.mean()}
    pf = pd.read_parquet(FIN / "cmdty_fundamental" / "pairs.parquet")
    pf["corr"] = [corr[m].at[a, b] if m in corr else np.nan for m, a, b in zip(pf.m0, pf.root_a, pf.root_b)]
    B = pd.DataFrame({"Distance top 10, all": group(tr, pr),
                      "Distance top 10, no economic link": group(tr[~tr.link], pr[~pr.link]),
                      "Distance top 10, economically linked": group(tr[tr.link], pr[pr.link]),
                      "Economically linked spreads (fixed set)": group(tf, pf)}).T

    # ---------------- C. distance trades by formation correlation tercile
    q = pd.qcut(tr["corr"], 3, labels=["low", "middle", "high"])
    C = pd.DataFrame({f"{lab} correlation": {"corr range": f"{tr['corr'][q == lab].min():.2f}–"
                                                           f"{tr['corr'][q == lab].max():.2f}",
                                             "trades": int((q == lab).sum()),
                                             "mean %": ev(tr[q == lab])[0], "t": ev(tr[q == lab])[1],
                                             "% conv": 100 * (tr[q == lab].reason == "converged").mean(),
                                             "economically linked %": 100 * tr[q == lab].link.mean()}
                      for lab in ["low", "middle", "high"]}).T

    md = ["# Commodity pairs: chosen by the distance method vs. chosen for an economic link", "",
          "Distance top 10 per formation, 1980–2024 (`output/final/cmdty_dist10`); linked spreads = the 11 fixed "
          "pairs of `FUNDAMENTAL` (`output/final/cmdty_fundamental`). Same trading rules. % per trade, t clustered "
          "by divergence day. corr = correlation of daily excess returns over the 12-month formation period. Long "
          "leg = contract that fell before the trade (bought), short leg = contract that rose (sold); "
          "trade return = long leg − short leg. Against 12m mom. = the long leg had the lower trailing 250-day "
          "return on the divergence day.", "",
          f"## A. Pairs most often selected by the distance method ({n_form} formations, {len(A)} distinct pairs)",
          "", A_out.to_markdown(floatfmt=".2f"), "",
          "## B. Distance-selected vs. economically linked pairs", "", B.to_markdown(floatfmt=".2f"), "",
          "## C. Distance trades by formation-period correlation tercile", "", C.to_markdown(floatfmt=".2f"), ""]
    (FIN / "commodity_pairs.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
