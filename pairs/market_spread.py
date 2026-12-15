"""Market-wide daily Corwin-Schultz bid-ask spread for J&W Table 8 (fn. 7).

Usage:  python -m pairs.market_spread
Output: data/processed/market_spread.parquet   date, cs_mkt, n_stocks

J&W fn. 7: "all common stocks trading at NYSE/AMEX/NASDAQ with a lagged market capitalization larger than the
first NYSE decile and a lagged stock price of at least 5 USD". Lagged = previous trading day of the stock; the NYSE
10th percentile is taken over NYSE common stocks that day. Two-day CS estimates (days t-1, t) as in
pairs.characteristics; both days need a closing trade (prc > 0) and valid high/low. Ours: pairs of days with
|prc_t / prc_t-1 - 1| > 50% are dropped (splits; the high/low file has no cfacpr). Nasdaq has high/low prices in
CRSP only from the 1980s, so earlier years are NYSE/AMEX only.
"""
import numpy as np
import pandas as pd

from .characteristics import corwin_schultz
from .config import CRSP_DIR, PROCESSED


def build() -> pd.DataFrame:
    names = pd.read_parquet(CRSP_DIR / "dsenames_all.parquet")
    names = names[["permno", "namedt", "nameendt", "shrcd", "exchcd"]].sort_values("namedt")
    names = names.dropna(subset=["permno", "namedt"])
    names["permno"] = names.permno.astype("int64")
    names["namedt"] = names.namedt.astype("datetime64[ns]")
    for c in ["shrcd", "exchcd"]:
        names[c] = names[c].astype("float64")
    out, carry = [], None
    years = sorted(int(p.stem.split("_")[1]) for p in CRSP_DIR.glob("hl_*.parquet"))
    for y in years:
        d = pd.read_parquet(CRSP_DIR / f"hl_{y}.parquet")
        if carry is not None:
            d = pd.concat([carry, d], ignore_index=True)
        d["date"] = d.date.astype("datetime64[ns]")
        d["permno"] = d.permno.astype("int64")
        d = pd.merge_asof(d.sort_values("date"), names, left_on="date", right_on="namedt", by="permno",
                          direction="backward")
        d = d[(d.date <= d.nameendt) & d.shrcd.isin([10, 11]) & d.exchcd.isin([1, 2, 3])]
        d = d.sort_values(["permno", "date"])
        d["me"] = d.prc.abs() * d.shrout
        p10 = d[d.exchcd == 1].groupby("date").me.quantile(0.1)
        ok = (d.prc > 0) & (d.askhi > 0) & (d.bidlo > 0) & (d.askhi >= d.bidlo)
        d["hi"], d["lo"], d["c"] = d.askhi.where(ok), d.bidlo.where(ok), d.prc.where(d.prc > 0)
        g = d.groupby("permno")
        for c in ["hi", "lo", "c", "me", "prc", "date"]:
            d[f"{c}0"] = g[c].shift(1)
        d = d[d.date.dt.year == y].dropna(subset=["hi", "lo", "hi0", "lo0", "c0"])
        d = d[(d.me0 > d.date0.map(p10)) & (d.prc0.abs() >= 5) & ((d.c / d.c0 - 1).abs() <= 0.5)]
        h1, l1 = d.hi.to_numpy(float), d.lo.to_numpy(float)
        c0 = d.c0.to_numpy(float)
        adj = np.where(l1 > c0, l1 - c0, np.where(h1 < c0, h1 - c0, 0.0))
        d["cs"] = corwin_schultz(d.hi0.to_numpy(float), d.lo0.to_numpy(float), h1 - adj, l1 - adj)
        out.append(d.groupby("date").cs.agg(cs_mkt="mean", n_stocks="size"))
        carry = pd.read_parquet(CRSP_DIR / f"hl_{y}.parquet").query("date == @last_day")
        print(f"  {y}: {int(out[-1].n_stocks.mean())} stocks/day, mean {out[-1].cs_mkt.mean():.4f}", flush=True)
    return pd.concat(out)


if __name__ == "__main__":
    df = build()
    df.to_parquet(PROCESSED / "market_spread.parquet")
    print(f"market_spread: {df.index.min().date()}..{df.index.max().date()}, {len(df):,} days")
