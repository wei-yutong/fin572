"""Factor data (Ken French library, Pastor-Stambaugh via WRDS) and the FF49 SIC map.

Usage:  python -m pairs.external
Outputs (data/processed/):
    factors_monthly.parquet  mktrf smb hml rf umd strev ltrev (decimals) + ps_innov ps_level ps_vwf
    ff49_sic.parquet         sic_lo sic_hi ind ind_name
"""
import re
import zipfile

import pandas as pd
import requests

from .config import PROCESSED, RAW, WRDS_USER

FRENCH = "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
FILES = {
    "ff3": "F-F_Research_Data_Factors_CSV.zip",
    "mom": "F-F_Momentum_Factor_CSV.zip",
    "strev": "F-F_ST_Reversal_Factor_CSV.zip",
    "ltrev": "F-F_LT_Reversal_Factor_CSV.zip",
    "sic49": "Siccodes49.zip",
}


def _download(name: str) -> str:
    """Download a Ken French zip into data/raw/ and return the text of its single member."""
    RAW.mkdir(parents=True, exist_ok=True)
    path = RAW / FILES[name]
    if not path.exists():
        r = requests.get(FRENCH + FILES[name], timeout=60)
        r.raise_for_status()
        path.write_bytes(r.content)
    with zipfile.ZipFile(path) as z:
        member = z.namelist()[0]
        return z.read(member).decode("latin-1")


def _first_monthly_block(text: str) -> pd.DataFrame:
    """Parse the first block of YYYYMM rows (the monthly table) of a French CSV."""
    lines = text.splitlines()
    header, rows = None, []
    for i, ln in enumerate(lines):
        if re.match(r"^\s*\d{6}\s*,", ln):
            if header is None:
                header = [h.strip() for h in lines[i - 1].split(",")]
            rows.append([x.strip() for x in ln.split(",")])
        elif rows:
            break
    df = pd.DataFrame(rows, columns=["yyyymm"] + header[1:])
    df["month"] = pd.PeriodIndex(df.pop("yyyymm"), freq="M")
    df = df.set_index("month").astype(float) / 100.0
    return df


def factors() -> pd.DataFrame:
    ff3 = _first_monthly_block(_download("ff3")).rename(
        columns={"Mkt-RF": "mktrf", "SMB": "smb", "HML": "hml", "RF": "rf"})
    mom = _first_monthly_block(_download("mom"))
    mom.columns = ["umd"]
    st = _first_monthly_block(_download("strev"))
    st.columns = ["strev"]
    lt = _first_monthly_block(_download("ltrev"))
    lt.columns = ["ltrev"]
    out = ff3.join([mom, st, lt], how="left")

    import wrds
    db = wrds.Connection(wrds_username=WRDS_USER)
    ps = db.raw_sql("select * from ff.liq_ps", date_cols=["date"])
    db.close()
    ps["month"] = ps.pop("date").dt.to_period("M")
    ps = ps.set_index("month").drop(columns=["yearmm"], errors="ignore").astype(float)
    ps = ps.rename(columns=lambda c: c if c.startswith("ps_") else "ps_" + c)
    ps = ps.where(ps > -99)          # -99 = missing (traded factor starts 1968)
    out = out.join(ps, how="left")
    return out


def ff49_map() -> pd.DataFrame:
    text = _download("sic49")
    recs, cur = [], None
    for ln in text.splitlines():
        m_rng = re.match(r"^\s*(\d{4})-(\d{4})", ln)
        m_ind = re.match(r"^\s*(\d{1,2})\s+([A-Za-z][\w]*)\s+(.*\S)?", ln)
        if m_rng and cur is not None:
            recs.append((int(m_rng.group(1)), int(m_rng.group(2)), cur[0], cur[1]))
        elif m_ind:
            cur = (int(m_ind.group(1)), m_ind.group(2))
    df = pd.DataFrame(recs, columns=["sic_lo", "sic_hi", "ind", "ind_name"])
    assert df.ind.nunique() == 49, df.ind.nunique()
    return df


def sic_to_ff49(sic: pd.Series, table: pd.DataFrame) -> pd.Series:
    """Vectorised SIC -> FF49 industry number (NaN if unmapped or sic<=0)."""
    import numpy as np
    lut = np.full(10000, np.nan)
    for r in table.itertuples():
        lut[r.sic_lo:r.sic_hi + 1] = r.ind
    s = sic.fillna(-1).astype(int).to_numpy()
    out = np.where((s > 0) & (s < 10000), lut[np.clip(s, 0, 9999)], np.nan)
    return pd.Series(out, index=sic.index)


if __name__ == "__main__":
    PROCESSED.mkdir(parents=True, exist_ok=True)
    m = ff49_map()
    m.to_parquet(PROCESSED / "ff49_sic.parquet", index=False)
    print(f"FF49 map: {len(m)} SIC ranges, {m.ind.nunique()} industries")
    f = factors()
    f.to_parquet(PROCESSED / "factors_monthly.parquet")
    print(f"factors: {f.index.min()}..{f.index.max()}, columns {list(f.columns)}")
    print(f.loc["1963-07":"2008-12"].describe().T[["count", "mean", "std"]])
