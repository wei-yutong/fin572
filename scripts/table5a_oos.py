"""J&W Table 5 Panel A robustness + 2009-2024 out-of-sample summary.

Prerequisite runs (each ~15 s):
    python scripts/run_baseline.py --tag r_no_util  --set exclude_utilities=true
    python scripts/run_baseline.py --tag r_unique   --set unique_firms=true
    python scripts/run_baseline.py --tag r_same_ind --set industry_mode=same
    python scripts/run_baseline.py --tag oos --first 2009-01 --last 2024-06
Output: output/tables/table5a.md, output/tables/oos.md
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import OUTPUT  # noqa: E402
from pairs.engine import UTILITIES_FF49  # noqa: E402
from scripts.run_baseline import event_time  # noqa: E402

T5A = {"Subperiod 1962-1977": ("baseline", "1962", "1977", 1.49, 29.16),
       "Subperiod 1978-1993": ("baseline", "1978", "1993", 1.09, 20.64),
       "Subperiod 1994-2008": ("baseline", "1994", "2008", 0.24, 4.01),
       "Excluding utilities": ("r_no_util", "1962", "2008", 1.02, 32.87),
       "Only different firms": ("r_unique", "1962", "2008", 1.08, 37.24),
       "Only same industry": ("r_same_ind", "1962", "2008", 1.39, 48.76)}


def trades(tag, first, last):
    t = pd.read_parquet(OUTPUT / tag / "trades.parquet")
    return t[(t.signal_date >= f"{first}-01-01") & (t.signal_date <= f"{last}-12-31")]


def util_share(tag):
    p = pd.read_parquet(OUTPUT / tag / "pairs.parquet")
    return 100 * (pd.concat([p.ind_a, p.ind_b]) == UTILITIES_FF49).mean()


def main():
    out = OUTPUT / "tables"
    out.mkdir(parents=True, exist_ok=True)

    rows = {}
    for lab, (tag, first, last, pm, pt) in T5A.items():
        e = event_time(trades(tag, first, last))
        rows[lab] = {"N": e["N"], "mean %": e["mean_%"], "t": e["t_clustered"], "% conv": e["pct_converge"],
                     "J&W mean %": pm, "J&W t": pt}
    t5 = pd.DataFrame(rows).T
    md = ["# Table 5 Panel A: robustness (event time, one-month returns)", "",
          "t clustered by divergence day. Utilities share of pair constituents: "
          f"baseline {util_share('baseline'):.1f}%, only different firms {util_share('r_unique'):.1f}% "
          "(J&W: 30% → roughly 17%).", "", t5.to_markdown(floatfmt=".2f"), ""]
    (out / "table5a.md").write_text("\n".join(md))
    print("\n".join(md))

    oos = trades("oos", "2009", "2024")
    ev = event_time(oos)
    by_y = oos.assign(year=oos.signal_date.dt.year).groupby("year").agg(
        N=("ret", "size"), mean_pct=("ret", lambda r: 100 * r.mean()),
        pct_conv=("reason", lambda s: 100 * (s == "converged").mean()))
    by_y["t"] = [event_time(oos[oos.signal_date.dt.year == y])["t_clustered"] for y in by_y.index]
    summ = Path(OUTPUT / "oos" / "summary.md").read_text()
    cal_tbl = summ[summ.index("## Calendar time"):summ.index("## Diagnostics")]
    md = ["# Out-of-sample 2009-2024 (signals 2009-01 to 2024-06; same rules as the baseline)", "",
          f"Event time: N = {ev['N']:,}, mean = {ev['mean_%']:.2f}% per trade (t = {ev['t_clustered']:.2f}), "
          f"{ev['pct_converge']:.1f}% converge. Baseline 1962-2008: 1.03% (t = 28.25), 30.5%; "
          "J&W 1994-2008: 0.24%.", "",
          "Before transaction costs. 2024 only has signals to June.", "",
          "## By signal year", "", by_y.to_markdown(floatfmt=".2f"), "", cal_tbl]
    (out / "oos.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
