"""Daily table of market-wide conditioning variables, keyed by trading date (shared input for Tables 6-8).

Usage:  python -m pairs.conditioning
Output: data/processed/market_daily.parquet

Columns
  mkt, mkt2            CRSP VW market return incl. dividends on the day, and its square   (J&W Table 6 controls)
  smb hml umd strev    daily Ken French factors                                           (J&W Table 6 controls)
  mkt_turn             NYSE/AMEX common-stock turnover: sum(vol) / sum(shares outstanding) (J&W Table 6 controls)
  year month weekday   calendar controls
  friday               1 on Fridays                                                       (Table 7)
  nber                 NBER recession month (FRED USREC)                                  (Table 7)
  mkt3y_neg            cumulative VW market return over the previous 756 trading days < 0 (Table 7)
  abs_sent             |Baker-Wurgler SENT_perp| of the month, 1965-07..2018-12            (Table 7)
  vix                  CBOE VIX close (1990+)                                             (Tables 7, 8)
  baa_aaa, ted         Moody's BAA-AAA spread, TED spread (FRED daily, 1986+)              (Table 8)
  libor                3m Eurodollar deposit rate, LIBOR stand-in (FRED DED3, 1971-2016)    (Table 8)
  cs_mkt               market-wide Corwin-Schultz spread, NYSE/AMEX/Nasdaq (pairs.market_spread) (Table 8)
  hpw_noise            Hu-Pan-Wang (2013) noise measure, bp (Jun Pan website, 1987+)       (Table 8)
  hasbrouck            annual mean Hasbrouck (2009) Gibbs effective cost (annual only)    (Table 8)
  preholiday           last trading day before an NYSE closure on a weekday               (Table 7C; holiday not identified)
"""
import numpy as np
import pandas as pd

from .config import CRSP_DIR, DATA, PROCESSED, RAW


def market_turnover(dates: pd.DatetimeIndex) -> pd.Series:
    names = pd.read_parquet(CRSP_DIR / "dsenames.parquet")
    names = names[names.shrcd.isin([10, 11]) & names.exchcd.isin([1, 2])][["permno", "namedt", "nameendt"]]
    out = []
    for y in sorted(set(dates.year)):
        f = CRSP_DIR / f"dsf_{y}.parquet"
        if not f.exists():
            continue
        d = pd.read_parquet(f, columns=["permno", "date", "vol", "shrout"]).dropna()
        d = d.merge(names, on="permno")
        d = d[(d.date >= d.namedt) & (d.date <= d.nameendt)]
        g = d.groupby("date")[["vol", "shrout"]].sum()
        # CRSP daily vol is in shares, shrout in thousands
        out.append(g.vol / (g.shrout * 1000.0))
    return pd.concat(out).rename("mkt_turn")


def hasbrouck_annual() -> pd.Series:
    """Equal-weighted cross-sectional mean of Hasbrouck's (2009) Gibbs effective-cost estimates c, CRSP common
    stocks (shrcd 10/11), by year. Only annual estimates are published, so this is an annual level."""
    cols = ["permno", "year", "ksample", "c", "beta", "varu", "sdu", "exchcd", "shrcd", "cfacpr",
            "start", "end", "ndays", "ntradedays"]
    g = pd.read_csv(RAW / "hasbrouck_gibbs2009.txt", sep=r"\s+", names=cols, na_values=".")
    g = g[g.shrcd.isin([10, 11]) & g.c.notna()]
    return g.groupby("year").c.mean().rename("hasbrouck")


def build() -> pd.DataFrame:
    dsi = pd.read_parquet(DATA / "wrds" / "dsi.parquet").set_index("date").sort_index()
    df = pd.DataFrame(index=dsi.index)
    df["mkt"] = dsi.vwretd
    df["mkt2"] = dsi.vwretd ** 2
    f = pd.read_parquet(PROCESSED / "factors_daily.parquet")
    df = df.join(f[["smb", "hml", "umd", "strev"]], how="left")
    df["mkt_turn"] = market_turnover(df.index)

    df["year"], df["month"], df["weekday"] = df.index.year, df.index.month, df.index.weekday
    df["friday"] = (df.weekday == 4).astype(int)

    fm = pd.read_parquet(PROCESSED / "fred_monthly.parquet")
    per = df.index.to_period("M")
    df["nber"] = fm.USREC.reindex(per).to_numpy()
    cum = np.log1p(dsi.vwretd).rolling(756, min_periods=756).sum().shift(1)
    df["mkt3y_neg"] = np.where(cum.isna(), np.nan, (cum < 0).astype(float))
    bw = pd.read_parquet(PROCESSED / "bw_sentiment.parquet")
    df["abs_sent"] = bw.sent_perp.abs().reindex(per).to_numpy()

    vix = pd.read_parquet(DATA / "wrds" / "cboe.parquet").groupby("date").mean()  # WRDS repeats some 1990s rows
    df["vix"] = vix.vix.where(vix.vix > 0).reindex(df.index)
    fd = pd.read_parquet(PROCESSED / "fred_daily.parquet")
    df["baa_aaa"] = fd.baa_aaa.reindex(df.index)
    df["ted"] = fd.TEDRATE.reindex(df.index)
    df["libor"] = fd.DED3.reindex(df.index)          # 3m Eurodollar deposit rate (FRED DED3, 1971-2016)

    # Table 8 market-wide liquidity proxies
    ms = PROCESSED / "market_spread.parquet"
    if ms.exists():
        df["cs_mkt"] = pd.read_parquet(ms).cs_mkt.reindex(df.index)
    hpw = pd.read_excel(RAW / "hpw_noise.xlsx", sheet_name="Noise_Daily")
    df["hpw_noise"] = hpw.set_index(pd.to_datetime(hpw.Date)).Noise_bp.reindex(df.index)
    df["hasbrouck"] = hasbrouck_annual().reindex(df.index.year).to_numpy()

    # pre-holiday: next trading day is more than one weekday away (NYSE closed on a weekday in between)
    nxt = pd.Series(df.index, index=df.index).shift(-1)
    gap_bdays = np.busday_count(df.index.values.astype("M8[D]"),
                                nxt.fillna(df.index[-1]).values.astype("M8[D]"))
    df["preholiday"] = (gap_bdays > 1).astype(int)
    df.iloc[-1, df.columns.get_loc("preholiday")] = 0
    return df


if __name__ == "__main__":
    df = build()
    df.to_parquet(PROCESSED / "market_daily.parquet")
    print(f"market_daily: {df.index.min().date()}..{df.index.max().date()}, {len(df):,} days")
    print(df.loc["1962":"2008"].describe().T[["count", "mean", "std", "min", "max"]].round(4).to_string())
