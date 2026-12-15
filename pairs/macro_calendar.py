"""Macroeconomic announcement calendar for J&W Table 6 (Savor & Wilson 2013-style news days).

Usage:  python -m pairs.macro_calendar
Output: data/processed/macro_days.parquet   date, cpi, ppi, emp, fomc (0/1), macro (any of the four)

Sources (all public, cached in data/raw/):
  CPI   release dates = ALFRED vintage dates of CPIAUCNS (1949+)
  PPI   release dates = ALFRED vintage dates of PPICRM (1978-2016) and PPIACO (1996+); no earlier PPI vintages in ALFRED
  Employment / unemployment = ALFRED vintage dates of PAYEMS (1955+) and UNRATE (1960+)
  FOMC  scheduled meetings from the Fed's FOMC historical pages (fomchistorical<year>.htm), 1964-2020;
        the announcement day is the last day of the meeting; conference calls and unscheduled/cancelled meetings are excluded.
Every vintage date of these series is a scheduled release; occasional out-of-cycle vintages
(e.g. corrections) are kept, which is conservative for a "news day" dummy.
"""
import re

import pandas as pd
import requests

from .config import PROCESSED, RAW

ALFRED = "https://alfred.stlouisfed.org/series/downloaddata?seid="
FED = "https://www.federalreserve.gov/monetarypolicy/fomchistorical{}.htm"
SERIES = {"cpi": ["CPIAUCNS"], "ppi": ["PPICRM", "PPIACO"], "emp": ["PAYEMS", "UNRATE"]}
MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"


def _cached(url: str, name: str) -> str:
    path = RAW / "macro" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        path.write_text(r.text)
    return path.read_text()


def vintage_dates(series: str) -> pd.DatetimeIndex:
    html = _cached(ALFRED + series, f"alfred_{series}.html")
    d = sorted(set(re.findall(r'<option value="(\d{4}-\d{2}-\d{2})">', html)))
    return pd.DatetimeIndex(pd.to_datetime(d))


def fomc_dates(first: int = 1964, last: int = 2020) -> pd.DataFrame:
    rows = []
    for y in range(first, last + 1):
        html = _cached(FED.format(y), f"fomc_{y}.html")
        for h in re.findall(r"<h5[^>]*>([^<]*)</h5>", html):
            h = " ".join(h.split())
            if "Meeting" not in h or "unscheduled" in h or "cancelled" in h:
                continue
            # "April/May 30-1 Meeting - 2013": month pair abbreviated before the day range
            mm = re.match(r"(\w+)/(\w+) (\d{1,2})-(\d{1,2}) Meeting - (\d{4})", h)
            if mm:
                rows.append({"date": pd.Timestamp(f"{mm.group(2)[:3]} {mm.group(4)} {mm.group(5)}"), "header": h})
                continue
            # "January 15 Meeting - 1970", "January 30-31 Meeting - 2001", "April 30-May 1 Meeting - 2002"
            m = re.match(rf"({MONTHS}) (\d{{1,2}})(?:\s*-\s*(?:({MONTHS}) )?(\d{{1,2}}))? Meeting - (\d{{4}})", h)
            if not m:
                print(f"  unparsed FOMC header: {h!r}")
                continue
            mon1, d1, mon2, d2, yr = m.groups()
            end = pd.Timestamp(f"{mon2 or mon1} {d2 or d1} {yr}")
            rows.append({"date": end, "header": h})
    return pd.DataFrame(rows).drop_duplicates("date")


def build() -> pd.DataFrame:
    days = {}
    for k, ss in SERIES.items():
        idx = pd.DatetimeIndex([])
        for s in ss:
            idx = idx.union(vintage_dates(s))
        days[k] = idx
    fomc = fomc_dates()
    days["fomc"] = pd.DatetimeIndex(fomc.date)
    allx = sorted(set().union(*[set(v) for v in days.values()]))
    out = pd.DataFrame({"date": allx})
    for k, v in days.items():
        out[k] = out.date.isin(v).astype(int)
    out["macro"] = out[list(days)].max(axis=1)
    return out


if __name__ == "__main__":
    df = build()
    df.to_parquet(PROCESSED / "macro_days.parquet", index=False)
    s = df[(df.date >= "1964-01-01") & (df.date <= "2008-12-31")]
    print(f"macro_days: {len(df):,} dates; 1964-2008 counts:")
    print(s.assign(y=s.date.dt.year).groupby("y")[["cpi", "ppi", "emp", "fomc", "macro"]].sum()
          .iloc[[0, 10, 15, 20, 30, 44]].to_string())
    for k in ["cpi", "ppi", "emp", "fomc"]:
        print(k, df.loc[df[k] == 1, "date"].min().date(), df.loc[df[k] == 1, "date"].max().date())
