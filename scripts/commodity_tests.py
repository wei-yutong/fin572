"""Formal tests for the commodity comparison (paper Section 4.3).

Prerequisite: python scripts/commodities.py   (writes output/final/cmdty_dist10, cmdty_fundamental)
Usage:  python scripts/commodity_tests.py
Output: output/final/commodity_tests.md

A. Do economically linked pairs converge more often, or earn more, than distance-selected pairs? Pooled
   regressions of the convergence dummy (x100) and the trade return (%) on a group dummy, t clustered by
   divergence day:
     1. the fixed set of linked spreads vs. the distance top 10 over the same period;
     2. within the distance top 10, linked vs. unlinked pairs.
   A pair that is both in the fixed set and selected by distance can trade on the same day in both samples;
   clustering by divergence day keeps those duplicates in one cluster.
B. Is one month too short? The same rules with the maximum holding period extended to 3 and 6 months
   (exit at the first crossing, as before). If linked spreads revert slowly, convergence rates should rise
   with the horizon by more than for the distance pairs.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.commodity_engine import FUNDAMENTAL, run  # noqa: E402
from pairs.config import OUTPUT, Params  # noqa: E402

FIN = OUTPUT / "final"
LINKED = {frozenset((a, b)) for a, b, _ in FUNDAMENTAL}


def diff(t: pd.DataFrame, flag: str) -> dict:
    """Difference (flag = 1 minus flag = 0) in convergence (pp) and mean return (pp), clustered by divergence day."""
    g = pd.factorize(t.signal_date)[0]
    X = sm.add_constant(t[flag].astype(float).to_numpy())
    out = {"N (flag=1)": int(t[flag].sum()), "N (flag=0)": int((~t[flag]).sum())}
    for name, y in [("converge", 100 * (t.reason == "converged").to_numpy(float)), ("return", 100 * t.ret.to_numpy())]:
        r = sm.OLS(y, X).fit(cov_type="cluster", cov_kwds={"groups": g})
        out[f"{name}: flag=1"] = r.params[0] + r.params[1]
        out[f"{name}: flag=0"] = r.params[0]
        out[f"{name}: diff"] = r.params[1]
        out[f"{name}: t"] = r.tvalues[1]
    return out


def summary(t: pd.DataFrame) -> dict:
    g = pd.factorize(t.signal_date)[0]
    r = sm.OLS(100 * t.ret.to_numpy(), np.ones(len(t))).fit(cov_type="cluster", cov_kwds={"groups": g})
    return {"trades": len(t), "% converge": 100 * (t.reason == "converged").mean(), "mean %": r.params[0],
            "t": r.tvalues[0], "days held": t.days_held.mean()}


def params(hold: int) -> Params:
    return Params(n_pairs=10, industry_mode="any", first_trading_month="1980-01", last_trading_month="2024-06",
                  max_hold_months=hold)


def main():
    dist = pd.read_parquet(FIN / "cmdty_dist10" / "trades.parquet")
    fund = pd.read_parquet(FIN / "cmdty_fundamental" / "trades.parquet")
    dist["linked"] = [frozenset(k) in LINKED for k in zip(dist.root_a, dist.root_b)]

    # ---------------- A. formal tests
    same = dist[dist.signal_date >= fund.signal_date.min()]
    pooled = pd.concat([fund.assign(fixed=True), same.assign(fixed=False)], ignore_index=True)
    A = pd.DataFrame({"Linked spreads (fixed set) vs. distance top 10, same period": diff(pooled, "fixed"),
                      "Distance top 10: linked vs. unlinked pairs": diff(dist, "linked")}).T

    # ---------------- B. longer holding periods
    rows = {}
    for hold in (1, 3, 6):
        d = run(params(hold))["trades"] if hold > 1 else dist
        f = run(params(hold), fixed=True)["trades"] if hold > 1 else fund
        rows[f"Distance top 10, hold ≤ {hold} m"] = summary(d)
        rows[f"Linked spreads, hold ≤ {hold} m"] = summary(f)
    B = pd.DataFrame(rows).T

    md = ["# Commodity pairs: formal tests and longer holding periods", "",
          "## A. Differences in convergence (pp) and mean return (pp per trade)", "",
          "OLS of the outcome on a group dummy; t clustered by divergence day. flag = 1 is the first group named.", "",
          A.to_markdown(floatfmt=".2f"), "",
          "## B. Same rules with a longer maximum holding period", "",
          "Exit at the first crossing or after the maximum holding period; returns over the whole holding period "
          "(%), before costs; t clustered by divergence day.", "",
          B.to_markdown(floatfmt=".2f"), ""]
    (FIN / "commodity_tests.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
