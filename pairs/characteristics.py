"""Firm and pair characteristics (J&W 2015 Table 3).

Usage:  python -m pairs.characteristics daily              # build daily matrices (once, ~2 min)
        python -m pairs.characteristics trades [--tag baseline]
Outputs:
    data/processed/{turn,dvol,cs}.npy      float32 T x N, aligned with dates.npy / permnos.npy
    output/<tag>/trade_chars.parquet       one row per trade, same order as trades.parquet

Definitions (J&W Table 3 notes unless marked "ours"):
    Formation window = the 12 months before the trading period ("the twelve-month period ending at the
    beginning of a pair's trading period").
    amihud      mean of |ret| / dollar volume in $ millions over the formation window
    turn        mean daily turnover (vol / shares outstanding) over the formation window
    idio        std of residuals from daily (ret - rf) on MKT, SMB, HML, UMD over the formation window
    cs          ours: mean of daily two-day Corwin-Schultz (2012) estimates over the formation window
                (Table 5B "average bid-ask spreads")
    size_dec    NYSE/AMEX market-cap decile (1-10) at the formation end; breakpoints from all NYSE/AMEX common
    me          market equity at the formation end ($ thousands)
    sp500       S&P 500 member at the formation end (CRSP dsp500list)
    mktshare    ME / total ME of NYSE/AMEX common stocks in the same FF49 industry at the formation end
    sales       ours: latest Compustat annual sales with fiscal year end at least 6 months before the
                formation end (CCM link)
    turn_d      turnover on the divergence day
    cs_d        Corwin-Schultz estimate for (divergence day - 1, divergence day)
    nanalyst    I/B/E/S FY1 EPS estimates (latest summary within 12 months; missing = 0), 1991+
    disp        I/B/E/S forecast dispersion stdev / |mean| (>= 2 estimates), 1991+
    common_analysts  brokers covering both firms in the formation-end year (pair level), 1991+
Pair variables: avg_<x> = mean of the two firms, dif_<x> = |difference|.

Corwin-Schultz details (ours, following CS 2012 Section 4): days with prc <= 0 (bid/ask quotes, no trade)
or a change in cfacpr are skipped; the overnight adjustment shifts day t's high and low when its range
lies entirely above or below day t-1's close; negative two-day estimates are set to 0.
"""
import argparse

import numpy as np
import pandas as pd

from .config import CRSP_DIR, DATA, OUTPUT, PROCESSED
from .panel import load

CHAR_VARS = ["size_dec", "amihud", "turn", "idio", "cs", "sp500", "mktshare", "sales", "turn_d", "cs_d",
             "nanalyst", "disp", "me"]


# ----------------------------------------------------------------------------- daily matrices
def corwin_schultz(h0, l0, h1, l1):
    """Two-day CS spread from (already overnight-adjusted) highs/lows of days 0 and 1."""
    k = 3 - 2 * np.sqrt(2)
    with np.errstate(divide="ignore", invalid="ignore"):
        beta = np.log(h0 / l0) ** 2 + np.log(h1 / l1) ** 2
        gamma = np.log(np.maximum(h0, h1) / np.minimum(l0, l1)) ** 2
        alpha = (np.sqrt(2 * beta) - np.sqrt(beta)) / k - np.sqrt(gamma / k)
        s = 2 * (np.exp(alpha) - 1) / (1 + np.exp(alpha))
    return np.maximum(s, 0)


def build_daily():
    dates = np.load(PROCESSED / "dates.npy")
    permnos = np.load(PROCESSED / "permnos.npy")
    T, N = len(dates), len(permnos)
    mats = {k: np.full((T, N), np.nan, np.float32) for k in ["turn", "dvol", "hi", "lo", "prc", "cfac"]}
    for y in range(pd.Timestamp(dates[0]).year, pd.Timestamp(dates[-1]).year + 1):
        d = pd.read_parquet(CRSP_DIR / f"dsf_{y}.parquet", columns=["permno", "date", "prc", "vol", "shrout", "cfacpr"])
        hl = pd.read_parquet(CRSP_DIR / f"hl_{y}.parquet", columns=["permno", "date", "askhi", "bidlo"])
        d = d.merge(hl, on=["permno", "date"], how="left")
        d = d[d.permno.isin(permnos)]
        ti = np.searchsorted(dates, d.date.values.astype("datetime64[ns]"))
        ni = np.searchsorted(permnos, d.permno.values)
        prc = d.prc.to_numpy(np.float64)
        mats["turn"][ti, ni] = d.vol / (d.shrout * 1000.0)
        mats["dvol"][ti, ni] = np.abs(prc) * d.vol / 1e6
        traded = prc > 0
        ok = traded & (d.askhi > 0) & (d.bidlo > 0) & (d.askhi >= d.bidlo)
        mats["hi"][ti, ni] = np.where(ok, d.askhi, np.nan)
        mats["lo"][ti, ni] = np.where(ok, d.bidlo, np.nan)
        mats["prc"][ti, ni] = np.where(traded, prc, np.nan)
        mats["cfac"][ti, ni] = d.cfacpr
        print(f"  {y}", end="", flush=True)
    print()
    h0, l0, c0, f0 = mats["hi"][:-1], mats["lo"][:-1], mats["prc"][:-1], mats["cfac"][:-1]
    h1, l1, f1 = mats["hi"][1:].copy(), mats["lo"][1:].copy(), mats["cfac"][1:]
    up = l1 > c0                       # whole day-1 range above previous close: shift down
    dn = h1 < c0                       # whole day-1 range below previous close: shift up
    adj = np.where(up, l1 - c0, np.where(dn, h1 - c0, 0)).astype(np.float32)
    h1 -= adj
    l1 -= adj
    cs = corwin_schultz(h0, l0, h1, l1).astype(np.float32)
    cs[f0 != f1] = np.nan
    cs = np.vstack([np.full((1, N), np.nan, np.float32), cs])
    np.save(PROCESSED / "turn.npy", mats["turn"])
    np.save(PROCESSED / "dvol.npy", mats["dvol"])
    np.save(PROCESSED / "cs.npy", cs)
    print(f"daily matrices: {T} x {N}; CS non-missing {np.isfinite(cs).mean():.1%}")


# ----------------------------------------------------------------------------- firm-level at formation
def _sp500_matrix(months, permnos):
    sp = pd.read_parquet(DATA / "wrds" / "sp500.parquet")
    M = np.zeros((len(months), len(permnos)), bool)
    sp = sp[sp.permno.isin(permnos)]
    for r in sp.itertuples():
        j = np.searchsorted(permnos, r.permno)
        a = np.searchsorted(months, np.datetime64(r.start, "ns"))
        b = np.searchsorted(months, np.datetime64(r.ending, "ns"), side="right")
        M[a:b, j] = True
    return M


def _sales_lookup():
    s = pd.read_parquet(DATA / "wrds" / "funda_sales.parquet").dropna(subset=["sale"])
    lk = pd.read_parquet(DATA / "wrds" / "ccm_link.parquet")
    lk["linkenddt"] = lk.linkenddt.fillna(pd.Timestamp("2099-12-31"))
    m = s.merge(lk, on="gvkey")
    m = m[(m.datadate >= m.linkdt) & (m.datadate <= m.linkenddt)]
    m = m.sort_values(["permno", "datadate"]).drop_duplicates(["permno", "datadate"], keep="last")
    m["avail"] = m.datadate + pd.DateOffset(months=6)
    m["permno"] = m.permno.astype("int64")
    m["avail"] = m.avail.astype("datetime64[ns]")
    return m[["permno", "avail", "sale"]].sort_values("avail")


def firm_chars(pairs: pd.DataFrame, panel: dict, lut: np.ndarray) -> pd.DataFrame:
    """One row per (m0, permno) appearing in pairs."""
    dates, months, permnos = panel["dates"], panel["months"], panel["permnos"]
    ret, turn, dvol, cs = panel["ret"], panel["turn"], panel["dvol"], panel["cs"]
    fac = pd.read_parquet(PROCESSED / "factors_daily.parquet").reindex(pd.DatetimeIndex(dates))
    F = fac[["mktrf", "smb", "hml", "umd"]].to_numpy()
    rf = fac.rf.to_numpy()
    day_month = np.searchsorted(months, dates)
    month_start = np.searchsorted(day_month, np.arange(len(months) + 1))
    mlabel = pd.DatetimeIndex(months).to_period("M")
    sp = _sp500_matrix(months, permnos)
    out = []
    for m0_lab, g in pairs.groupby("m0"):
        m0 = int(mlabel.get_loc(pd.Period(m0_lab, "M")))
        fe, f0, f1 = m0 - 1, month_start[m0 - 12], month_start[m0]
        pn = np.unique(np.r_[g.permno_a.values, g.permno_b.values])
        cols = np.searchsorted(permnos, pn)
        R = ret[f0:f1, cols].astype(np.float64)
        X = np.column_stack([np.ones(f1 - f0), F[f0:f1]])
        Y = R - rf[f0:f1, None]
        good = np.isfinite(X).all(1)
        b, *_ = np.linalg.lstsq(X[good], np.nan_to_num(Y[good]), rcond=None)
        idio = (Y[good] - X[good] @ b).std(axis=0, ddof=X.shape[1])
        with np.errstate(divide="ignore", invalid="ignore"):
            ami = np.nanmean(np.where(dvol[f0:f1, cols] > 0, np.abs(R) / dvol[f0:f1, cols], np.nan), axis=0)
        # NYSE/AMEX common universe at formation end
        me = panel["me_m"][fe]
        listed = np.isin(panel["exchcd_m"][fe], (1, 2)) & np.isin(panel["shrcd_m"][fe], (10, 11)) & (me > 0)
        bps = np.quantile(me[listed], np.linspace(0.1, 0.9, 9))
        sic = panel["siccd_m"][fe].astype(int)
        ind_all = np.where((sic > 0) & (sic < 10000), lut[np.clip(sic, 0, 9999)], np.nan)
        ind_tot = pd.Series(me[listed]).groupby(ind_all[listed]).sum()
        ind_c = ind_all[cols]
        out.append(pd.DataFrame({
            "m0": m0_lab, "permno": pn.astype("int64"), "fe_date": pd.Timestamp(months[fe]),
            "me": me[cols], "size_dec": 1 + np.searchsorted(bps, me[cols], side="right"),
            "amihud": ami, "turn": np.nanmean(turn[f0:f1, cols], axis=0), "idio": idio,
            "cs": np.nanmean(cs[f0:f1, cols], axis=0), "sp500": sp[fe, cols].astype(float),
            "mktshare": me[cols] / ind_tot.reindex(ind_c).to_numpy()}))
    fc = pd.concat(out, ignore_index=True)
    sales = _sales_lookup()
    fc = pd.merge_asof(fc.sort_values("fe_date"), sales, left_on="fe_date", right_on="avail", by="permno",
                       direction="backward").drop(columns="avail").rename(columns={"sale": "sales"})
    return fc


# ----------------------------------------------------------------------------- I/B/E/S
IBES_START = pd.Timestamp("1990-12-31")   # J&W: analyst tests start in 1991


def _ibes_link():
    lk = pd.read_parquet(DATA / "wrds" / "ibes_link.parquet").dropna(subset=["permno"])
    lk = lk[lk.score <= 2]
    lk["permno"] = lk.permno.astype("int64")
    return lk


def add_ibes(fc: pd.DataFrame) -> pd.DataFrame:
    """nanalyst (FY1 EPS estimates, latest summary within 12 months of the formation end; missing = 0),
    disp = stdev / |mean| (needs >= 2 estimates). NaN before 1991."""
    s = pd.read_parquet(DATA / "wrds" / "ibes_statsum.parquet")
    lk = _ibes_link()
    s = s.merge(lk, on="ticker")
    s = s[(s.statpers >= s.sdate) & (s.statpers <= s.edate)]
    s = s.sort_values(["permno", "statpers", "numest"]).drop_duplicates(["permno", "statpers"], keep="last")
    s["statpers"] = s.statpers.astype("datetime64[ns]")
    s = s[["permno", "statpers", "numest", "meanest", "stdev"]].sort_values("statpers")
    for c in ["numest", "meanest", "stdev"]:
        s[c] = s[c].astype("float64")
    fc = pd.merge_asof(fc.sort_values("fe_date"), s, left_on="fe_date", right_on="statpers", by="permno",
                       direction="backward", tolerance=pd.Timedelta(days=365))
    post = fc.fe_date >= IBES_START
    fc["nanalyst"] = np.where(post, fc.numest.fillna(0), np.nan)
    with np.errstate(divide="ignore", invalid="ignore"):
        fc["disp"] = np.where(post & (fc.numest >= 2) & (fc.meanest.abs() > 0),
                              fc.stdev / fc.meanest.abs(), np.nan)
    return fc.drop(columns=["statpers", "numest", "meanest", "stdev"])


def common_analysts(tr: pd.DataFrame, fe_dates: pd.Series) -> pd.Series:
    """Number of brokers issuing FY1 EPS forecasts for both pair firms in the formation-end year."""
    b = pd.read_parquet(DATA / "wrds" / "ibes_brokers.parquet").dropna(subset=["estimator"])
    lk = _ibes_link()
    b = b.merge(lk, on="ticker")
    b = b[(b.year >= b.sdate.dt.year) & (b.year <= b.edate.dt.year)]
    sets = b.groupby(["permno", "year"]).estimator.agg(frozenset).to_dict()
    yr = fe_dates.dt.year.to_numpy()
    empty = frozenset()
    out = [len(sets.get((a, y), empty) & sets.get((c, y), empty)) for a, c, y in
           zip(tr.permno_a.to_numpy(), tr.permno_b.to_numpy(), yr)]
    return pd.Series(np.where(fe_dates >= IBES_START, out, np.nan), index=tr.index, dtype=float)


# ----------------------------------------------------------------------------- trade level
def trade_chars(tag: str = "baseline") -> pd.DataFrame:
    panel = load(mmap=True)
    for k in ["turn", "dvol", "cs"]:
        panel[k] = np.load(PROCESSED / f"{k}.npy", mmap_mode="r")
    m = pd.read_parquet(PROCESSED / "ff49_sic.parquet")
    lut = np.full(10000, np.nan)
    for r in m.itertuples():
        lut[r.sic_lo:r.sic_hi + 1] = r.ind
    tr = pd.read_parquet(OUTPUT / tag / "trades.parquet")
    pairs = pd.read_parquet(OUTPUT / tag / "pairs.parquet")
    pairs = pairs[pairs.m0.isin(tr.m0.unique())]
    fc = add_ibes(firm_chars(pairs, panel, lut)).set_index(["m0", "permno"])
    ti = np.searchsorted(panel["dates"], tr.signal_date.values.astype("datetime64[ns]"))
    out = pd.DataFrame(index=tr.index)
    legs = {}
    for leg in "ab":
        f = fc.reindex(pd.MultiIndex.from_arrays([tr.m0, tr[f"permno_{leg}"]])).reset_index(drop=True)
        f.index = tr.index
        cj = np.searchsorted(panel["permnos"], tr[f"permno_{leg}"].values)
        f["turn_d"] = np.asarray(panel["turn"][ti, cj], float)
        f["cs_d"] = np.asarray(panel["cs"][ti, cj], float)
        legs[leg] = f
    for v in CHAR_VARS:
        a, b = legs["a"][v], legs["b"][v]
        out[f"avg_{v}"] = (a + b) / 2
        out[f"dif_{v}"] = (a - b).abs()
        out[f"a_{v}"], out[f"b_{v}"] = a, b
    out["avg_log_me"] = (np.log(legs["a"].me) + np.log(legs["b"].me)) / 2
    out["both_sp500"] = legs["a"].sp500 * legs["b"].sp500
    out["common_analysts"] = common_analysts(tr, legs["a"].fe_date)
    out["cum_gap"] = tr.spread_at_signal.abs()
    out["retdiff_d"] = tr.retdiff_signal_day
    out.insert(0, "m0", tr.m0)
    out.insert(1, "rank", tr["rank"])
    out.insert(2, "signal_date", tr.signal_date)
    out.to_parquet(OUTPUT / tag / "trade_chars.parquet")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["daily", "trades"])
    ap.add_argument("--tag", default="baseline")
    a = ap.parse_args()
    if a.what == "daily":
        build_daily()
    else:
        tc = trade_chars(a.tag)
        print(tc.filter(regex="^(avg|dif)_|cum_gap|retdiff").describe().T[["count", "mean", "50%"]].to_string())
