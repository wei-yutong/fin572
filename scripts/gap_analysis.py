"""Where does the remaining gap to J&W come from?

Gap in the baseline: our pairs are less close (avg sigma 3.2% vs an implied 2.8%), fewer trades (91.8k vs 103.4k),
lower convergence (30.5% vs 36.2%).

Variants (each ~15 s):
    python scripts/run_baseline.py --tag g_rearm<k> --set rearm=level rearm_level=<k>   k = 0.5, 1.0, 1.5
    python scripts/run_baseline.py --tag g_price --set trade_filter=price
    python scripts/run_baseline.py --tag g_median_screened --set size_median_universe=screened
Output: output/tables/gap.md
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import OUTPUT  # noqa: E402

VARIANTS = {"baseline (re-arm on crossing)": "baseline", "re-arm inside 0.5σ": "g_rearm0.5",
            "re-arm inside 1.0σ": "g_rearm1.0", "re-arm inside 1.5σ": "g_rearm1.5",
            "re-arm inside 2σ (band)": "v_rearm_band", "screen: prc > 0 instead of vol > 0": "g_price",
            "size median over screened stocks": "g_median_screened"}
SUB = [("1962", "1977", 1.49), ("1978", "1993", 1.09), ("1994", "2008", 0.24)]


def row(tag):
    t = pd.read_parquet(OUTPUT / tag / "trades.parquet")
    p = pd.read_parquet(OUTPUT / tag / "pairs.parquet")
    f = pd.read_csv(OUTPUT / tag / "formation.csv")
    r = {"N": len(t), "mean %": 100 * t.ret.mean(), "% conv": 100 * (t.reason == "converged").mean(),
         "gap at open %": 100 * t.spread_at_signal.abs().mean(), "avg σ pairs %": 100 * p.sigma.mean(),
         "eligible stocks": f.n_eligible.mean()}
    for a, b, _ in SUB:
        s = t[(t.signal_date >= f"{a}-01-01") & (t.signal_date <= f"{b}-12-31")]
        r[f"{a}-{b[2:]}"] = 100 * s.ret.mean()
    return r


def main():
    rows = {lab: row(tag) for lab, tag in VARIANTS.items() if (OUTPUT / tag).exists()}
    rows["J&W"] = {"N": 103386, "mean %": 0.97, "% conv": 36.2, "gap at open %": 6.68,
                   **{f"{a}-{b[2:]}": v for a, b, v in SUB}}
    t = pd.DataFrame(rows).T

    b = pd.read_parquet(OUTPUT / "baseline" / "trades.parquet")
    p = pd.read_parquet(OUTPUT / "baseline" / "pairs.parquet")
    f = pd.read_csv(OUTPUT / "baseline" / "formation.csv")
    p["decade"] = pd.PeriodIndex(p.m0, freq="M").year // 10 * 10
    b["decade"] = b.signal_date.dt.year // 10 * 10
    f["decade"] = pd.PeriodIndex(f.m0, freq="M").year // 10 * 10
    dec = pd.DataFrame({
        "avg σ %": 100 * p.groupby("decade").sigma.mean(),
        "avg distance (x1e4)": 1e4 * p.groupby("decade").dist.mean(),
        "eligible stocks": f.groupby("decade").n_eligible.mean(),
        "trades": b.groupby("decade").size(),
        "trades per pair": b.groupby("decade").size() / p.groupby("decade").size(),
        "% conv": 100 * b.groupby("decade").apply(lambda x: (x.reason == "converged").mean()),
        "gap at open %": 100 * b.groupby("decade").spread_at_signal.apply(lambda x: x.abs().mean()),
        "mean %": 100 * b.groupby("decade").ret.mean()})
    implied = 6.68 / t.loc["baseline (re-arm on crossing)", "gap at open %"] * \
        t.loc["baseline (re-arm on crossing)", "avg σ pairs %"]
    md = ["# Remaining replication gap", "",
          "## Variants", "", t.to_markdown(floatfmt=".2f"), "",
          f"Implied J&W σ ≈ 6.68 / our gap at open × our σ = {implied:.2f}% (ours "
          f"{t.loc['baseline (re-arm on crossing)', 'avg σ pairs %']:.2f}%).", "",
          "## Baseline by decade", "", dec.to_markdown(floatfmt=".2f"), ""]
    (OUTPUT / "tables" / "gap.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
