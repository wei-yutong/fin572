"""Commodity futures data for the commodity extension (Datastream futures via WRDS, `tr_ds_fut`).

Usage:  python -m pairs.commodities pull        # contract info + daily settlements (~5 min)
        python -m pairs.commodities build       # rolled excess-return series + carry -> data/processed/cmdty_*.parquet

CME Group contracts (NYMEX, COMEX, CBOT soy complex, CME livestock) are not licensed in our WRDS Datastream
subscription after ~2015, so the universe is ICE, ICE US softs, LME, TOCOM and CBOT corn and wheat (1978 to
June 2015; Datastream lists contracts expiring as late as 2018, but their prices stop in July 2015).

Returns (ours): Datastream's continuous series splice raw prices, so returns across a roll are not tradable. We
roll individual contracts ourselves. Daily return = settle_t / settle_t-1 - 1 of the contract held, i.e. the
excess return of a fully collateralised long position. Bad prints are removed first (clean_prices). Roll rule:
    front     hold the nearest contract until ROLL_DAYS trading days before the earlier of its first notice day
              and last trading day, then switch to the next one (Western exchanges);
    deferred  TOCOM convention: the most active Japanese contract is the farthest-dated, so hold the most
              deferred contract with a price, switching when a new one is listed.
Carry = ln(F_near / F_next) * 365 / days between their last trading days (annualised roll yield), from the two
nearest contracts outside the roll window.
"""
import argparse

import numpy as np
import pandas as pd

from .config import DATA, PROCESSED, WRDS_USER

WRDS_DIR = DATA / "wrds"
ROLL_DAYS = 5

# root: (Datastream contrcode, name, sector, roll rule)
CONTRACTS = {
    "LLC": (1575, "Brent crude (ICE)", "energy", "front"),
    "LTC": (1696, "WTI crude (ICE)", "energy", "front"),
    "LHO": (1550, "Heating oil (ICE)", "energy", "front"),
    "LLE": (1576, "Gasoil (ICE)", "energy", "front"),
    "LNG": (1612, "UK natural gas (ICE)", "energy", "front"),
    "LCP": (1481, "Copper (LME)", "metals", "front"),
    "LAH": (1441, "Aluminium (LME)", "metals", "front"),
    "LZZ": (1753, "Zinc (LME)", "metals", "front"),
    "LNI": (1614, "Nickel (LME)", "metals", "front"),
    "LED": (1502, "Lead (LME)", "metals", "front"),
    "LTI": (1699, "Tin (LME)", "metals", "front"),
    "JAU": (2960, "Gold (TOCOM)", "metals", "deferred"),
    "JSV": (2985, "Silver (TOCOM)", "metals", "deferred"),
    "JPL": (2976, "Platinum (TOCOM)", "metals", "deferred"),
    "NKC": (2038, "Coffee C (ICE US)", "softs", "front"),
    "NSB": (2104, "Sugar #11 (ICE US)", "softs", "front"),
    "NCT": (1992, "Cotton #2 (ICE US)", "softs", "front"),
    "NCC": (1980, "Cocoa (ICE US)", "softs", "front"),
    "NJO": (2036, "Orange juice (ICE US)", "softs", "front"),
    "LCA": (1471, "Cocoa (ICE London)", "softs", "front"),
    "LSW": (1690, "White sugar (ICE London)", "softs", "front"),
    "LWH": (1736, "Feed wheat (ICE London)", "grains", "front"),
    "CC.": (288, "Corn (CBOT)", "grains", "front"),
    "CW.": (430, "Wheat (CBOT)", "grains", "front"),
}


def pull():
    import wrds
    WRDS_DIR.mkdir(parents=True, exist_ok=True)
    codes = ",".join(str(v[0]) for v in CONTRACTS.values())
    db = wrds.Connection(wrds_username=WRDS_USER)
    info = db.raw_sql(f"""
        select futcode, contrcode, dsmnem, contrname, contrdate, isocurrcode, unitdesc, startdate, lasttrddate,
               firstnoticedate, sttlmntdate
        from tr_ds_fut.wrds_contract_info where contrcode in ({codes})
    """, date_cols=["startdate", "lasttrddate", "firstnoticedate", "sttlmntdate"])
    info = info[info.dsmnem.str[:3].isin(CONTRACTS)]
    info.to_parquet(WRDS_DIR / "fut_contracts.parquet", index=False)
    print(f"contracts: {len(info):,}")
    fc = ",".join(str(int(x)) for x in info.futcode.unique())
    px = db.raw_sql(f"""
        select futcode, date_ as date, settlement, volume, openinterest from tr_ds_fut.dsfutcontrval
        where futcode in ({fc}) and settlement > 0
    """, date_cols=["date"])
    px.to_parquet(WRDS_DIR / "fut_prices.parquet", index=False)
    print(f"prices: {len(px):,} rows, {px.date.min().date()}..{px.date.max().date()}")
    db.close()


def clean_prices(px: pd.DataFrame) -> tuple[pd.DataFrame, int]:
    """Drop bad prints: a settlement more than 3x away from the median of its own contract's 21 surrounding
    observations (Datastream has decimal-shifted prices on zero-volume days and garbage first prints)."""
    px = px.sort_values(["futcode", "date"])
    med = px.groupby("futcode").settlement.transform(lambda s: s.rolling(21, center=True, min_periods=1).median())
    ratio = px.settlement / med
    bad = (ratio > 3) | (ratio < 1 / 3)
    return px[~bad], int(bad.sum())


def _roll_one(root: str, info: pd.DataFrame, px: pd.DataFrame, rule: str) -> pd.DataFrame:
    ci = info[info.dsmnem.str[:3] == root].copy()
    ci["expiry"] = ci[["firstnoticedate", "lasttrddate"]].min(axis=1)
    ci = ci.dropna(subset=["expiry"]).sort_values("expiry")
    p = px[px.futcode.isin(ci.futcode)].pivot_table(index="date", columns="futcode", values="settlement")
    p = p[ci.futcode[ci.futcode.isin(p.columns)]]          # columns ordered by expiry
    dates = p.index
    exp = ci.set_index("futcode").expiry.reindex(p.columns)
    # last day each contract may be held: ROLL_DAYS trading days before expiry
    pos_exp = np.searchsorted(dates.values, exp.values.astype("datetime64[ns]"))
    hold_until = dates[np.clip(pos_exp - ROLL_DAYS, 0, len(dates) - 1)]
    has = p.notna().to_numpy()
    rows = []
    held = None
    P = p.to_numpy()
    cols = list(p.columns)
    for t in range(1, len(dates)):
        d = dates[t]
        live = [j for j in range(len(cols)) if has[t - 1, j] and has[t, j] and d <= hold_until[j]]
        if not live:
            held = None
            continue
        if rule == "front":
            j = live[0]
        else:                                   # deferred: the farthest-dated contract trading on both days
            j = live[-1]
        r = P[t, j] / P[t - 1, j] - 1
        nxt = live[1] if len(live) > 1 else None
        carry = np.nan
        if nxt is not None:
            days = (exp.iloc[nxt] - exp.iloc[live[0]]).days
            if days > 0:
                carry = np.log(P[t, live[0]] / P[t, nxt]) * 365.0 / days
        rows.append((d, r, cols[j], carry, j != held and held is not None))
        held = j
    out = pd.DataFrame(rows, columns=["date", "ret", "futcode", "carry", "rolled"])
    out["root"] = root
    return out


def build():
    info = pd.read_parquet(WRDS_DIR / "fut_contracts.parquet")
    px = pd.read_parquet(WRDS_DIR / "fut_prices.parquet")
    listed = px.futcode.map(info.set_index("futcode").startdate)
    pre = px.date < listed
    px, nbad = clean_prices(px[~pre])
    print(f"dropped {int(pre.sum()):,} prices dated before listing and {nbad:,} bad settlement prints")
    allr = []
    for root, (_, name, sector, rule) in CONTRACTS.items():
        r = _roll_one(root, info, px, rule)
        allr.append(r)
        print(f"  {root} {name:28s} {r.date.min().date()}..{r.date.max().date()} {len(r):6,} days, "
              f"ann. ret {252 * r.ret.mean():+.1%}, vol {np.sqrt(252) * r.ret.std():.1%}, "
              f"|ret|>20% days {int((r.ret.abs() > 0.2).sum())}")
    long = pd.concat(allr, ignore_index=True)
    long.to_parquet(PROCESSED / "cmdty_long.parquet", index=False)
    meta = pd.DataFrame([(k, *v) for k, v in CONTRACTS.items()], columns=["root", "contrcode", "name", "sector", "roll"])
    meta.to_parquet(PROCESSED / "cmdty_meta.parquet", index=False)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("what", choices=["pull", "build"])
    a = ap.parse_args()
    pull() if a.what == "pull" else build()
