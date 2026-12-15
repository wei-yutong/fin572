"""Turn the yearly CRSP pulls into dense date x permno matrices the engine can slice.

Usage:  python -m pairs.panel
Outputs (data/processed/):
    dates.npy, permnos.npy           axis labels (daily dates, sorted permnos)
    ret.npy      float32 T x N       daily return incl. delisting return (NaN = no observation)
    traded.npy   bool    T x N       observed return AND prc > 0 (a closing trade, not a bid/ask midpoint)
    volpos.npy   bool    T x N       observed return AND volume > 0 (J&W's screen)
    months.npy                       month-end trading dates (one per calendar month)
    me_m.npy     float32 M x N       market equity on the last trading day of each month
    exchcd_m / shrcd_m / siccd_m     int16 M x N, CRSP names as of each month end (0 = not listed)
    delist_report.csv                how delisting returns were filled
"""
import numpy as np
import pandas as pd

from .config import CRSP_DIR, PROCESSED, Params


def load_dsf() -> pd.DataFrame:
    files = sorted(CRSP_DIR.glob("dsf_*.parquet"))
    if not files:
        raise SystemExit("no CRSP files - run python -m pairs.wrds_pull first")
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    return df


def merge_delisting(dsf: pd.DataFrame, delist: pd.DataFrame, dates: np.ndarray, p: Params):
    d = delist[delist.dlstcd.fillna(100) != 100].copy()      # 100 = still active
    lo, hi = p.shumway_code_range
    perf = d.dlstcd.between(lo, hi)
    d["fill"] = np.where(d.dlret.notna(), "reported",
                np.where(perf, "shumway", "missing_set_0"))
    d["dlret_used"] = d.dlret
    d.loc[d.dlret.isna() & perf, "dlret_used"] = p.shumway_missing_dlret
    d["dlret_used"] = d.dlret_used.fillna(0.0)

    # align delisting date with the trading calendar (first trading day on/after dlstdt)
    idx = np.searchsorted(dates, d.dlstdt.values.astype("datetime64[ns]"))
    d = d[idx < len(dates)].copy()
    d["date"] = dates[idx[idx < len(dates)]]

    # never put the delisting return before the stock's last observed day
    last = dsf.groupby("permno").date.max().rename("last_obs")
    d = d.join(last, on="permno")
    d["date"] = d[["date", "last_obs"]].max(axis=1)

    rep = d.groupby("fill").size().rename("n").reset_index()
    m = dsf.merge(d[["permno", "date", "dlret_used"]], on=["permno", "date"], how="outer")
    has = m.dlret_used.notna()
    base = m.ret.astype("float64")
    m.loc[has, "ret"] = ((1 + base[has].fillna(0.0)) * (1 + m.loc[has, "dlret_used"]) - 1).astype("float32")
    return m.drop(columns="dlret_used"), rep


def build(p: Params = Params()):
    PROCESSED.mkdir(parents=True, exist_ok=True)
    dsf = load_dsf()
    names = pd.read_parquet(CRSP_DIR / "dsenames.parquet")
    delist = pd.read_parquet(CRSP_DIR / "dsedelist.parquet")
    cal = pd.read_parquet(CRSP_DIR / "calendar.parquet").date
    dates = np.array(sorted(set(dsf.date.unique()) | set(cal[(cal >= dsf.date.min()) & (cal <= dsf.date.max())])),
                     dtype="datetime64[ns]")

    dsf, rep = merge_delisting(dsf, delist, dates, p)
    rep.to_csv(PROCESSED / "delist_report.csv", index=False)
    print("delisting fills:\n", rep.to_string(index=False))

    permnos = np.sort(dsf.permno.unique()).astype(np.int32)
    T, N = len(dates), len(permnos)
    ti = np.searchsorted(dates, dsf.date.values.astype("datetime64[ns]"))
    ni = np.searchsorted(permnos, dsf.permno.values)

    ret = np.full((T, N), np.nan, dtype=np.float32)
    ret[ti, ni] = dsf.ret.values
    traded = np.zeros((T, N), dtype=bool)          # closing trade (CRSP prc > 0)
    traded[ti, ni] = dsf.ret.notna().values & (dsf.prc.fillna(-1).values > 0)
    volpos = np.zeros((T, N), dtype=bool)          # J&W: no missing return, no zero volume
    volpos[ti, ni] = dsf.ret.notna().values & (dsf.vol.fillna(0).values > 0)

    # month-end ME
    per = pd.DatetimeIndex(dates).to_period("M")
    month_end_idx = np.flatnonzero(np.r_[per[1:] != per[:-1], True])
    months = dates[month_end_idx]
    me = np.full((T, N), np.nan, dtype=np.float32)
    me[ti, ni] = (np.abs(dsf.prc.values) * dsf.shrout.values).astype(np.float32)
    me_m = me[month_end_idx]
    del me

    # names as of month end
    M = len(months)
    ex = np.zeros((M, N), np.int16)
    sh = np.zeros((M, N), np.int16)
    sic = np.zeros((M, N), np.int16)
    names = names[names.permno.isin(permnos)]
    for r in names.itertuples():
        j = np.searchsorted(permnos, r.permno)
        a = np.searchsorted(months, np.datetime64(r.namedt, "ns"))
        b = np.searchsorted(months, np.datetime64(r.nameendt, "ns"), side="right")
        ex[a:b, j] = r.exchcd if pd.notna(r.exchcd) else 0
        sh[a:b, j] = r.shrcd if pd.notna(r.shrcd) else 0
        s = r.siccd if pd.notna(r.siccd) and r.siccd > 0 else (r.hsiccd if pd.notna(r.hsiccd) else 0)
        sic[a:b, j] = s

    for name, arr in dict(dates=dates, permnos=permnos, ret=ret, traded=traded, volpos=volpos, months=months,
                          me_m=me_m, exchcd_m=ex, shrcd_m=sh, siccd_m=sic).items():
        np.save(PROCESSED / f"{name}.npy", arr)
    print(f"panel: {T:,} days x {N:,} permnos, {M} months, "
          f"{np.isfinite(ret).sum():,} returns ({pd.Timestamp(dates[0]).date()}..{pd.Timestamp(dates[-1]).date()})")


def load(mmap: bool = True) -> dict:
    mode = "r" if mmap else None
    out = {}
    for name in ["dates", "permnos", "months", "me_m", "exchcd_m", "shrcd_m", "siccd_m"]:
        out[name] = np.load(PROCESSED / f"{name}.npy")
    for name in ["ret", "traded", "volpos"]:
        out[name] = np.load(PROCESSED / f"{name}.npy", mmap_mode=mode)
    return out


if __name__ == "__main__":
    build()
