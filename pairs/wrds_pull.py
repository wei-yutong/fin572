"""Pull CRSP daily stock data, names and delistings from WRDS.

Usage:  python -m pairs.wrds_pull [--start 1962] [--end 2024]

Pulls every permno that was ever an NYSE/AMEX ordinary common share (shrcd 10/11,
exchcd 1/2). Returns are kept for those permnos even after they move exchange, so
that open positions can still be marked to market. One parquet file per year.
"""
import argparse
import time

import wrds

from .config import CRSP_DIR, WRDS_USER

UNIVERSE_SQL = """
    select distinct permno from crsp.dsenames
    where shrcd in (10, 11) and exchcd in (1, 2)
"""


def pull(start: int, end: int, overwrite: bool = False):
    CRSP_DIR.mkdir(parents=True, exist_ok=True)
    db = wrds.Connection(wrds_username=WRDS_USER)

    names = db.raw_sql(f"""
        select permno, namedt, nameendt, shrcd, exchcd, siccd, hsiccd, ticker, comnam, permco
        from crsp.dsenames where permno in ({UNIVERSE_SQL})
    """, date_cols=["namedt", "nameendt"])
    names.to_parquet(CRSP_DIR / "dsenames.parquet", index=False)
    print(f"dsenames: {len(names):,} rows, {names.permno.nunique():,} permnos")

    delist = db.raw_sql(f"""
        select permno, dlstdt, dlstcd, dlret, dlretx, nwperm
        from crsp.dsedelist where permno in ({UNIVERSE_SQL})
    """, date_cols=["dlstdt"])
    delist.to_parquet(CRSP_DIR / "dsedelist.parquet", index=False)
    print(f"dsedelist: {len(delist):,} rows")

    cal = db.raw_sql("select date from crsp.dsi order by date", date_cols=["date"])
    cal.to_parquet(CRSP_DIR / "calendar.parquet", index=False)

    for y in range(start, end + 1):
        out = CRSP_DIR / f"dsf_{y}.parquet"
        if out.exists() and not overwrite:
            continue
        t0 = time.time()
        df = db.raw_sql(f"""
            select permno, date, ret, prc, vol, shrout, cfacpr
            from crsp.dsf
            where date between '{y}-01-01' and '{y}-12-31'
              and permno in ({UNIVERSE_SQL})
        """, date_cols=["date"])
        df["permno"] = df.permno.astype("int32")
        for c in ["ret", "prc", "vol", "shrout", "cfacpr"]:
            df[c] = df[c].astype("float32")
        df.to_parquet(out, index=False)
        print(f"{y}: {len(df):,} rows, {df.permno.nunique():,} permnos, {time.time() - t0:.0f}s", flush=True)

    db.close()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", type=int, default=1962)
    ap.add_argument("--end", type=int, default=2024)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    pull(a.start, a.end, a.overwrite)
