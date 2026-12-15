"""Public downloads: daily factors, FRED series, Baker-Wurgler sentiment.

Usage:  python -m pairs.public_extra
Outputs (data/processed/):
    factors_daily.parquet  mktrf smb hml rf umd strev (decimals), indexed by date
                           (divergence-day controls; 12-month FF3+UMD residuals for idiosyncratic volatility)
    fred_daily.parquet     DBAA DAAA TEDRATE DED3 (percent), plus baa_aaa; USD3MTD156N (LIBOR) no longer on FRED
    fred_monthly.parquet   USREC (NBER recession), BAA AAA
    bw_sentiment.parquet   Baker-Wurgler orthogonalised sentiment (SENT_perp), monthly
Raw files are cached in data/raw/. Each item is independent; failures are reported, not fatal.
"""
import io
import re
import zipfile

import pandas as pd
import requests

from .config import PROCESSED, RAW

FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
DAILY = {"ff3": "F-F_Research_Data_Factors_daily_CSV.zip",
         "umd": "F-F_Momentum_Factor_daily_CSV.zip",
         "strev": "F-F_ST_Reversal_Factor_daily_CSV.zip"}
FRED = "https://fred.stlouisfed.org/graph/fredgraph.csv?id="
FRED_DAILY = ["DBAA", "DAAA", "TEDRATE", "USD3MTD156N", "DED3"]  # DED3 = 3m Eurodollar deposit (LIBOR stand-in)
FRED_MONTHLY = ["USREC", "BAA", "AAA"]
BW_URL = "https://pages.stern.nyu.edu/~jwurgler/data/Investor_Sentiment_Data_20190327_POST.xlsx"
UA = {}  # FRED rejects spoofed browser user agents; the library default works


def _get(url: str, cache_name: str) -> bytes:
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / cache_name
    if not path.exists():
        r = requests.get(url, timeout=120, headers=UA)
        r.raise_for_status()
        path.write_bytes(r.content)
    return path.read_bytes()


def _french_daily(fname: str) -> pd.DataFrame:
    with zipfile.ZipFile(io.BytesIO(_get(FRENCH + fname, fname))) as z:
        text = z.read(z.namelist()[0]).decode("latin-1")
    lines = text.splitlines()
    header, rows = None, []
    for i, ln in enumerate(lines):
        if re.match(r"^\s*\d{8}\s*,", ln):
            if header is None:
                header = [h.strip() for h in lines[i - 1].split(",")]
            rows.append([x.strip() for x in ln.split(",")])
        elif rows:
            break
    df = pd.DataFrame(rows, columns=["date"] + header[1:])
    df["date"] = pd.to_datetime(df.date, format="%Y%m%d")
    return df.set_index("date").astype(float) / 100.0


def factors_daily() -> pd.DataFrame:
    ff3 = _french_daily(DAILY["ff3"]).rename(columns={"Mkt-RF": "mktrf", "SMB": "smb", "HML": "hml", "RF": "rf"})
    umd = _french_daily(DAILY["umd"]).set_axis(["umd"], axis=1)
    st = _french_daily(DAILY["strev"]).set_axis(["strev"], axis=1)
    return ff3.join([umd, st], how="left")


def _fred(series: str) -> pd.Series:
    df = pd.read_csv(io.BytesIO(_get(FRED + series, f"fred_{series}.csv")))
    df.columns = ["date", series]
    df["date"] = pd.to_datetime(df.date)
    return pd.to_numeric(df.set_index("date")[series], errors="coerce")


def fred_daily() -> pd.DataFrame:
    got = []
    for s in FRED_DAILY:
        try:
            got.append(_fred(s))
        except requests.HTTPError as e:  # USD3MTD156N (ICE LIBOR) was removed from FRED after 2022
            print(f"  warning: FRED {s} unavailable ({e.response.status_code}); skipped")
    df = pd.concat(got, axis=1)
    df["baa_aaa"] = df.DBAA - df.DAAA
    return df


def fred_monthly() -> pd.DataFrame:
    df = pd.concat([_fred(s) for s in FRED_MONTHLY], axis=1)
    df.index = df.index.to_period("M")
    return df


def bw_sentiment() -> pd.DataFrame:
    raw = pd.read_excel(io.BytesIO(_get(BW_URL, "bw_sentiment.xlsx")), sheet_name=None)
    # the data sheet has a yearmo column and SENT^perp (orthogonalised) column
    for name, df in raw.items():
        cols = {c: str(c).strip().lower() for c in df.columns}
        ym = next((c for c, low in cols.items() if low.startswith("yearmo")), None)
        # orthogonalised index is "SENT^⊥" (the ⊥ is often lost, leaving "SENT^"); raw index is plain "SENT"
        perp = next((c for c, low in cols.items()
                     if low.startswith("sent") and ("^" in low or "perp" in low or "⊥" in low)), None)
        if ym is not None and perp is not None:
            out = df[[ym, perp]].dropna()
            out.columns = ["yearmo", "sent_perp"]
            out["month"] = pd.PeriodIndex(out.pop("yearmo").astype(int).astype(str), freq="M")
            return out.set_index("month").apply(pd.to_numeric, errors="coerce").dropna()  # "." = missing
    raise ValueError(f"no yearmo/SENT_perp columns found; sheets: "
                     f"{ {k: list(v.columns) for k, v in raw.items()} }")


ITEMS = {"factors_daily": factors_daily, "fred_daily": fred_daily, "fred_monthly": fred_monthly,
         "bw_sentiment": bw_sentiment}

if __name__ == "__main__":
    PROCESSED.mkdir(parents=True, exist_ok=True)
    failed = []
    for name, fn in ITEMS.items():
        try:
            df = fn()
            df.to_parquet(PROCESSED / f"{name}.parquet")
            print(f"{name}: {df.index.min()}..{df.index.max()}, {len(df):,} rows, columns {list(df.columns)}")
        except Exception as e:
            print(f"FAILED {name}: {type(e).__name__}: {e}")
            failed.append(name)
    print("done" + (f"; failed: {failed}" if failed else ""))
