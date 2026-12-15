"""Additional WRDS pulls: conditioning variables for Tables 3 and 5B-8.

Usage:  python -m pairs.wrds_extra [--only hl,sp500,...] [--start 1960] [--end 2024]

Writes to data/crsp/ (CRSP) and data/wrds/ (everything else). Each item is independent;
a failing item is reported and skipped so the rest still download.

  hl        daily askhi/bidlo/prc/shrout for NYSE/AMEX/Nasdaq common stocks -> crsp/hl_<year>.parquet
            (Corwin-Schultz spreads: firm-level for Tables 3/5B; market-wide incl. Nasdaq for Table 8, fn. 7)
  names_all dsenames for the NYSE/AMEX/Nasdaq universe (exchange as of date, for the Table 8 universe)
  dsi       CRSP daily index (vwretd, ewretd): divergence-day market return, 3-year market return (Table 7)
  sp500     crsp.dsp500list membership spells (Table 3)
  dist      crsp.dsedist declaration dates (dividend news, Table 6)
  rdq       Compustat fundq report dates + CCM link (earnings news, Table 6)
  sales     Compustat funda annual sales (Table 5B)
  vix       CBOE VIX/VXO (Tables 7, 8)
  ibes      I/B/E/S FY1 EPS summary, broker-level coverage, CRSP link (Tables 5B, 6D)
  ba        closing bid/ask 1993+ for the NYSE/AMEX universe -> crsp/ba_<year>.parquet (transaction costs)
"""
import argparse
import time
from pathlib import Path

import pandas as pd
import wrds

from .config import CRSP_DIR, DATA, WRDS_USER

WRDS_DIR = DATA / "wrds"

UNIV_ALL = """
    select distinct permno from crsp.dsenames
    where shrcd in (10, 11) and exchcd in (1, 2, 3)
"""


def save(df: pd.DataFrame, path: Path, label: str):
    df.to_parquet(path, index=False)
    print(f"{label}: {len(df):,} rows -> {path.relative_to(DATA.parent)}", flush=True)


def pull_hl(db, start, end, overwrite):
    for y in range(start, end + 1):
        out = CRSP_DIR / f"hl_{y}.parquet"
        if out.exists() and not overwrite:
            continue
        t0 = time.time()
        df = db.raw_sql(f"""
            select permno, date, askhi, bidlo, prc, shrout
            from crsp.dsf
            where date between '{y}-01-01' and '{y}-12-31' and permno in ({UNIV_ALL})
        """, date_cols=["date"])
        df["permno"] = df.permno.astype("int32")
        for c in ["askhi", "bidlo", "prc", "shrout"]:
            df[c] = df[c].astype("float32")
        df.to_parquet(out, index=False)
        print(f"hl {y}: {len(df):,} rows, {time.time() - t0:.0f}s", flush=True)


def pull_ba(db, start, end, overwrite):
    """Closing bid/ask (CRSP dsf) for the NYSE/AMEX universe, for quoted-spread transaction costs (1993+)."""
    for y in range(max(start, 1993), end + 1):
        out = CRSP_DIR / f"ba_{y}.parquet"
        if out.exists() and not overwrite:
            continue
        df = db.raw_sql(f"""
            select permno, date, bid, ask from crsp.dsf
            where date between '{y}-01-01' and '{y}-12-31' and bid > 0 and ask > 0
              and permno in (select distinct permno from crsp.dsenames
                             where shrcd in (10, 11) and exchcd in (1, 2))
        """, date_cols=["date"])
        df["permno"] = df.permno.astype("int32")
        df[["bid", "ask"]] = df[["bid", "ask"]].astype("float32")
        df.to_parquet(out, index=False)
        print(f"ba {y}: {len(df):,} rows", flush=True)


def pull_names_all(db):
    save(db.raw_sql(f"""
        select permno, namedt, nameendt, shrcd, exchcd, siccd from crsp.dsenames
        where permno in ({UNIV_ALL})
    """, date_cols=["namedt", "nameendt"]), CRSP_DIR / "dsenames_all.parquet", "names_all")


def pull_dsi(db):
    save(db.raw_sql("select date, vwretd, vwretx, ewretd, totval from crsp.dsi order by date",
                    date_cols=["date"]), WRDS_DIR / "dsi.parquet", "dsi")


def pull_sp500(db):
    save(db.raw_sql("select permno, start, ending from crsp.dsp500list",
                    date_cols=["start", "ending"]), WRDS_DIR / "sp500.parquet", "sp500")


def pull_dist(db):
    save(db.raw_sql("""
        select permno, distcd, divamt, dclrdt, exdt, rcrddt, paydt from crsp.dsedist
        where distcd between 1000 and 1999
    """, date_cols=["dclrdt", "exdt", "rcrddt", "paydt"]), WRDS_DIR / "dsedist.parquet", "dist")


def pull_rdq(db):
    save(db.raw_sql("""
        select gvkey, datadate, fyearq, fqtr, rdq from comp.fundq
        where indfmt = 'INDL' and datafmt = 'STD' and popsrc = 'D' and consol = 'C' and rdq is not null
    """, date_cols=["datadate", "rdq"]), WRDS_DIR / "fundq_rdq.parquet", "rdq")
    save(db.raw_sql("""
        select gvkey, lpermno as permno, linktype, linkprim, linkdt, linkenddt from crsp.ccmxpf_lnkhist
        where linktype in ('LU', 'LC') and linkprim in ('P', 'C')
    """, date_cols=["linkdt", "linkenddt"]), WRDS_DIR / "ccm_link.parquet", "ccm_link")


def pull_sales(db):
    save(db.raw_sql("""
        select gvkey, datadate, fyear, sale from comp.funda
        where indfmt = 'INDL' and datafmt = 'STD' and popsrc = 'D' and consol = 'C'
    """, date_cols=["datadate"]), WRDS_DIR / "funda_sales.parquet", "sales")


def pull_vix(db):
    save(db.raw_sql("select * from cboe.cboe order by date", date_cols=["date"]),
         WRDS_DIR / "cboe.parquet", "vix")


def pull_ibes(db):
    """Analyst coverage and dispersion (Tables 5B, 6D). FY1 EPS, US file, 1985-2024."""
    save(db.raw_sql("""
        select ticker, statpers, numest, meanest, stdev from ibes.statsum_epsus
        where fpi = '1' and measure = 'EPS' and statpers between '1985-01-01' and '2024-12-31'
    """, date_cols=["statpers"]), WRDS_DIR / "ibes_statsum.parquet", "ibes_statsum")
    # distinct (firm, broker, year) for common analyst coverage
    save(db.raw_sql("""
        select distinct ticker, estimator, extract(year from anndats)::int as year from ibes.det_epsus
        where fpi = '1' and measure = 'EPS' and anndats between '1985-01-01' and '2024-12-31'
    """), WRDS_DIR / "ibes_brokers.parquet", "ibes_brokers")
    save(db.raw_sql("select ticker, permno, sdate, edate, score from wrdsapps.ibcrsphist",
                    date_cols=["sdate", "edate"]), WRDS_DIR / "ibes_link.parquet", "ibes_link")


ITEMS = {"names_all": pull_names_all, "dsi": pull_dsi, "sp500": pull_sp500, "dist": pull_dist,
         "rdq": pull_rdq, "sales": pull_sales, "vix": pull_vix, "ibes": pull_ibes, "hl": None, "ba": None}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default=",".join(ITEMS))
    ap.add_argument("--start", type=int, default=1960)
    ap.add_argument("--end", type=int, default=2024)
    ap.add_argument("--overwrite", action="store_true")
    a = ap.parse_args()
    WRDS_DIR.mkdir(parents=True, exist_ok=True)
    db = wrds.Connection(wrds_username=WRDS_USER)
    failed = []
    for name in a.only.split(","):
        try:
            if name == "hl":
                pull_hl(db, a.start, a.end, a.overwrite)
            elif name == "ba":
                pull_ba(db, a.start, a.end, a.overwrite)
            else:
                ITEMS[name](db)
        except Exception as e:  # keep going; report at the end
            print(f"FAILED {name}: {type(e).__name__}: {e}", flush=True)
            failed.append(name)
    db.close()
    print("done" + (f"; failed: {failed}" if failed else ""))


if __name__ == "__main__":
    main()
