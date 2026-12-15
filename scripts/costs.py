"""Transaction-cost-adjusted pairs returns, in sample (1994-2008) and out of sample (2009-2024).

Prerequisites: python -m pairs.wrds_extra --only ba; python -m pairs.characteristics trades --tag {baseline,oos}
Usage:  python scripts/costs.py
Output: output/tables/costs.md

Cost per round trip (ours) = sum over the two legs of the half-spread paid at entry and at exit.
  quoted  CRSP closing relative quoted spread (ask - bid) / midpoint on the entry and exit days (last quote within
          5 trading days); available 1993+. Effective spreads are usually below quoted, so "quoted" is an upper
          bound and "half quoted" a common effective-spread approximation.
  CS      formation-period average Corwin-Schultz spread of each leg (pairs.characteristics); known to overstate
          spreads when true spreads are small relative to volatility (large caps after decimalisation, 2001+).
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.config import CRSP_DIR, OUTPUT  # noqa: E402
from scripts.run_baseline import event_time  # noqa: E402

STRESS = {"COVID crash (2020-02-20..2020-04-30)": ("2020-02-20", "2020-04-30"),
          "2020 rest of year": ("2020-05-01", "2020-12-31"),
          "2022 rate-hike bear market": ("2022-01-01", "2022-12-31")}


def quoted_spreads() -> pd.DataFrame:
    q = pd.concat([pd.read_parquet(f) for f in sorted(CRSP_DIR.glob("ba_*.parquet"))], ignore_index=True)
    mid = (q.ask + q.bid) / 2
    q["qs"] = ((q.ask - q.bid) / mid).where((q.ask >= q.bid) & (mid > 0))
    q = q.dropna(subset=["qs"])
    q = q[q.qs < 0.5]
    q["permno"] = q.permno.astype("int64")
    q["date"] = q.date.astype("datetime64[ns]")
    return q[["permno", "date", "qs"]].sort_values("date")


def leg_spread(tr, q, leg, when):
    x = pd.DataFrame({"permno": tr[f"permno_{leg}"].astype("int64").to_numpy(),
                      "date": tr[when].astype("datetime64[ns]").to_numpy(), "i": np.arange(len(tr))})
    m = pd.merge_asof(x.sort_values("date"), q, on="date", by="permno", direction="backward",
                      tolerance=pd.Timedelta(days=7))
    return m.sort_values("i").qs.to_numpy()


def with_costs(tag: str, q: pd.DataFrame) -> pd.DataFrame:
    tr = pd.read_parquet(OUTPUT / tag / "trades.parquet")
    tc = pd.read_parquet(OUTPUT / tag / "trade_chars.parquet")
    tr = tr[tr.signal_date >= "1994-01-01"].copy()
    tc = tc.loc[tr.index]
    tr["cost_quoted"] = sum(leg_spread(tr, q, leg, w) / 2 for leg in "ab" for w in ["entry_date", "exit_date"])
    tr["cost_cs"] = tc.a_cs + tc.b_cs
    return tr


def summarise(tr: pd.DataFrame, label: str) -> dict:
    t = tr.dropna(subset=["cost_quoted"])
    out = {"period": label, "N": len(t), "gross %": 100 * t.ret.mean(),
           "t gross": event_time(t)["t_clustered"] if len(t) > 10 else np.nan,
           "quoted cost %": 100 * t.cost_quoted.mean(), "CS cost %": 100 * t.cost_cs.mean()}
    for name, c in [("net quoted", t.cost_quoted), ("net half-quoted", t.cost_quoted / 2), ("net CS", t.cost_cs)]:
        x = t.assign(ret=t.ret - c)
        out[f"{name} %"] = 100 * x.ret.mean()
        out[f"t {name}"] = event_time(x)["t_clustered"] if len(x) > 10 else np.nan
    return out


def main():
    q = quoted_spreads()
    ins, oos = with_costs("baseline", q), with_costs("oos", q)
    rows = [summarise(ins, "1994-2008 (in sample)"), summarise(oos, "2009-2024 (out of sample)")]
    for lab, (a, b) in STRESS.items():
        rows.append(summarise(oos[(oos.signal_date >= a) & (oos.signal_date <= b)], lab))
    t = pd.DataFrame(rows).set_index("period")
    yrs = pd.DataFrame([summarise(g, str(y)) for y, g in oos.groupby(oos.signal_date.dt.year)]).set_index("period")
    cols = ["N", "gross %", "quoted cost %", "net quoted %", "net half-quoted %", "t net half-quoted"]
    md = ["# Transaction costs: in sample 1994-2008 vs out of sample 2009-2024", "",
          "One-month event-time returns per trade (%). Cost = half-spread at entry + half-spread at exit, both legs. "
          "Quoted = CRSP closing quoted spread; half-quoted approximates effective spreads; CS = formation-period "
          "Corwin-Schultz (overstates spreads for large caps after decimalisation). t clustered by divergence day. "
          "Trades without a quote within 7 days of entry/exit are dropped (5.6% in 1994-2008, none after 2009). "
          "Before decimalisation (2001) quotes were in eighths/sixteenths and NYSE effective spreads were well below "
          "quoted.", "",
          t.to_markdown(floatfmt=".2f"), "", "## Out of sample by signal year", "",
          yrs[cols].to_markdown(floatfmt=".2f"), ""]
    (OUTPUT / "tables" / "costs.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
