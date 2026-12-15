"""The J&W pairs engine applied to commodity futures (commodity extension).

Reuses pairs.engine.Engine unchanged for formation, trading, event- and calendar-time returns; only the universe
and (optionally) the pair selection differ.

Panel: union of all trading days across exchanges; a contract's return is 0 on days its exchange is closed
(price unchanged) and NaN before it starts / after it ends.
Universe (ours): contracts with a price on >= MIN_COVERAGE of the formation days and on the last formation day.
The stock rule "no missing day" would drop contracts for foreign exchange holidays.
Sectors play the role of FF49 industries. Default industry_mode = "any" (with 4 sectors, requiring different
sectors would exclude the economically natural pairs); same- vs cross-sector results are reported separately.
"""
import numpy as np
import pandas as pd

from .config import PROCESSED, Params
from .engine import Engine

MIN_COVERAGE = 0.9
SECTORS = {"energy": 1, "metals": 2, "softs": 3, "grains": 4}
# economically linked spreads (fundamental pairs)
FUNDAMENTAL = [("LTC", "LLC", "WTI–Brent"), ("LHO", "LLC", "Heating oil–Brent (crack)"),
               ("LLE", "LLC", "Gasoil–Brent (crack)"), ("JAU", "JSV", "Gold–silver"),
               ("JAU", "JPL", "Gold–platinum"), ("CC.", "CW.", "Corn–wheat (CBOT)"),
               ("CW.", "LWH", "CBOT–London wheat"), ("LCP", "LAH", "Copper–aluminium"),
               ("LZZ", "LED", "Zinc–lead"), ("NSB", "LSW", "Raw–white sugar"), ("NCC", "LCA", "NY–London cocoa")]


def load_panel():
    long = pd.read_parquet(PROCESSED / "cmdty_long.parquet")
    meta = pd.read_parquet(PROCESSED / "cmdty_meta.parquet").set_index("root")
    R = long.pivot_table(index="date", columns="root", values="ret").sort_index()
    roots = list(meta.index[meta.index.isin(R.columns)])
    R = R[roots]
    has = R.notna()
    # 0 return on exchange holidays inside a contract's life; NaN outside it
    first, last = has.idxmax(), has[::-1].idxmax()
    life = pd.DataFrame({c: (R.index >= first[c]) & (R.index <= last[c]) for c in roots}, index=R.index)
    R = R.where(~(life & R.isna()), 0.0)
    dates = R.index.values.astype("datetime64[ns]")
    per = pd.DatetimeIndex(dates).to_period("M")
    months = dates[np.flatnonzero(np.r_[per[1:] != per[:-1], True])]
    M, N = len(months), len(roots)
    zeros = np.zeros((M, N), np.int16)
    panel = dict(dates=dates, months=months, permnos=np.arange(N), ret=R.to_numpy(np.float64),
                 volpos=has.to_numpy(), traded=has.to_numpy(), me_m=np.ones((M, N), np.float32),
                 exchcd_m=zeros, shrcd_m=zeros, siccd_m=zeros)
    sector = np.array([SECTORS[meta.loc[r, "sector"]] for r in roots], float)
    return panel, roots, sector, meta


class CommodityEngine(Engine):
    def __init__(self, panel, roots, sector, p: Params):
        super().__init__(panel, np.full(10000, np.nan), p)
        self.roots, self.sector = roots, sector

    def universe(self, fe, f0, f1):
        cov = self.screen[f0:f1].mean(axis=0)
        ok = (cov >= MIN_COVERAGE) & self.screen[f1 - 1]
        cols = np.flatnonzero(ok)
        return cols, self.sector[cols], dict(n_listed=int(self.screen[f1 - 1].sum()), n_full=int(ok.sum()),
                                             n_size=int(ok.sum()), n_eligible=int(ok.sum()), me_cut=np.nan)


class FixedPairsEngine(CommodityEngine):
    """Trade a fixed list of economically linked pairs whenever both contracts are in the universe."""

    def select_pairs(self, P, ind, cols):
        idx = {self.roots[c]: k for k, c in enumerate(cols)}
        ii, jj = [], []
        for a, b, _ in FUNDAMENTAL:
            if a in idx and b in idx:
                ii.append(idx[a])
                jj.append(idx[b])
        ii, jj = np.array(ii, int), np.array(jj, int)
        ssd = ((P[:, ii] - P[:, jj]) ** 2).sum(axis=0) if len(ii) else np.array([])
        return ii, jj, ssd


def run(params: Params, fixed: bool = False, first: str = "1980-01", last: str = "2024-06"):
    panel, roots, sector, meta = load_panel()
    eng = (FixedPairsEngine if fixed else CommodityEngine)(panel, roots, sector, params)
    res = eng.run(first, last, verbose=False)
    tr = res["trades"]
    names = dict(enumerate(roots))
    for leg in "ab":
        tr[f"root_{leg}"] = tr[f"permno_{leg}"].map(names)
    tr["same_sector"] = tr.ind_a == tr.ind_b
    res["pairs"]["root_a"] = res["pairs"].permno_a.map(names)
    res["pairs"]["root_b"] = res["pairs"].permno_b.map(names)
    return res
