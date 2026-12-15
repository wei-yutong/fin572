"""RavenPack News Analytics (Dow Jones edition, via WRDS) as a 2000+ substitute for J&W's newswire data.

Usage:  python -m pairs.ravenpack pull     # yearly firm-day story counts 2000-2024 + CUSIP link (~3 min)
        python -m pairs.ravenpack build    # data/processed/rp_news.parquet (permno, date, counts)

J&W use firm-specific articles from the Dow Jones News Service (Chan 2003, 1980-2000) for two tests:
  Table 6   newswire dummy = an article about either pair firm on the divergence day;
  Table 5B  newswire coverage = log yearly number of articles, orthogonalised to size (fn. 6).
Ours (judgment call 34):
  - ravenpack_dj.rpa_djpr_equities_<year>, entity_type COMP, country US, relevance >= 90 (RavenPack's
    threshold for a story that is about the firm rather than mentioning it);
  - n_articles: distinct journalist-written stories (news_type FULL-ARTICLE or NEWS-FLASH) from Dow Jones
    Newswires, the Wall Street Journal or Barron's, i.e. no press releases, tables or SEC-filing notices;
    n_any: all distinct stories incl. press releases (robustness);
  - timing: timestamps converted to New York time; a story at or after 16:00 belongs to the next trading day,
    weekends/holidays roll forward to the next trading day (it moves the next close-to-close return);
  - link: RavenPack CUSIP (9) -> CRSP stocknames ncusip (8), with overlapping date ranges.
"""
import argparse

import pandas as pd

from .config import DATA, PROCESSED, WRDS_USER

RP_DIR = DATA / "wrds" / "ravenpack"
YEARS = range(2000, 2025)
ARTICLE = ("source_name in ('Dow Jones Newswires', 'Wall Street Journal', 'Barrons') "
           "and news_type in ('FULL-ARTICLE', 'NEWS-FLASH')")


def pull():
    import wrds
    RP_DIR.mkdir(parents=True, exist_ok=True)
    db = wrds.Connection(wrds_username=WRDS_USER)
    for y in YEARS:
        f = RP_DIR / f"counts_{y}.parquet"
        if f.exists():
            continue
        x = db.raw_sql(f"""
            with s as (
              select rp_entity_id, rp_story_id, ({ARTICLE}) as article,
                     (timestamp_utc at time zone 'UTC') at time zone 'America/New_York' as ts_ny
              from ravenpack_dj.rpa_djpr_equities_{y}
              where entity_type = 'COMP' and country_code = 'US' and relevance >= 90)
            select rp_entity_id,
                   (case when ts_ny::time >= '16:00' then ts_ny::date + 1 else ts_ny::date end) as day,
                   count(distinct case when article then rp_story_id end) as n_articles,
                   count(distinct rp_story_id) as n_any
            from s group by 1, 2
        """, date_cols=["day"])
        x.to_parquet(f, index=False)
        print(f"{y}: {len(x):,} firm-days, {x.n_articles.sum():,} articles, {x.n_any.sum():,} stories")
    m = db.raw_sql("""select rp_entity_id, range_start, range_end, cusip
                      from ravenpack_common.wrds_rpa_company_mappings_hist
                      where entity_type = 'COMP' and cusip is not null""", date_cols=["range_start", "range_end"])
    m.to_parquet(RP_DIR / "rp_cusip.parquet", index=False)
    s = db.raw_sql("select permno, ncusip, namedt, nameenddt from crsp.stocknames where ncusip is not null",
                   date_cols=["namedt", "nameenddt"])
    s.to_parquet(RP_DIR / "crsp_stocknames.parquet", index=False)
    db.close()


def link() -> pd.DataFrame:
    """rp_entity_id -> permno with the overlapping validity range."""
    m = pd.read_parquet(RP_DIR / "rp_cusip.parquet")
    m["ncusip"] = m.cusip.str[:8]
    m["range_end"] = m.range_end.fillna(pd.Timestamp("2099-12-31"))
    s = pd.read_parquet(RP_DIR / "crsp_stocknames.parquet")
    s["nameenddt"] = s.nameenddt.fillna(pd.Timestamp("2099-12-31"))
    j = m.merge(s, on="ncusip")
    j["start"] = j[["range_start", "namedt"]].max(axis=1)
    j["end"] = j[["range_end", "nameenddt"]].min(axis=1)
    j = j[j.start <= j.end]
    return j[["rp_entity_id", "permno", "start", "end"]].drop_duplicates()


def build():
    cal = pd.DatetimeIndex(pd.read_parquet(DATA / "crsp" / "calendar.parquet").iloc[:, 0]).sort_values()
    x = pd.concat([pd.read_parquet(RP_DIR / f"counts_{y}.parquet") for y in YEARS], ignore_index=True)
    # roll to the next trading day (stories on non-trading days, and after-close stories pushed to day + 1)
    pos = cal.searchsorted(x.day.astype("datetime64[ns]"))
    x = x[pos < len(cal)]
    x["date"] = cal[pos[pos < len(cal)]]
    lk = link()
    j = x.merge(lk, on="rp_entity_id")
    j = j[(j.date >= j.start) & (j.date <= j.end)]
    out = j.groupby(["permno", "date"], as_index=False)[["n_articles", "n_any"]].sum()
    out["permno"] = out.permno.astype("int64")
    out.to_parquet(PROCESSED / "rp_news.parquet", index=False)
    n_ent = x.rp_entity_id.nunique()
    print(f"firm-days {len(out):,}; permnos {out.permno.nunique():,}; RavenPack entities linked "
          f"{j.rp_entity_id.nunique():,} of {n_ent:,}; articles {out.n_articles.sum():,}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["pull", "build"])
    a = ap.parse_args()
    pull() if a.what == "pull" else build()
