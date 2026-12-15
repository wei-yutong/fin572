"""Portfolio performance of the pairs strategies: calendar-time series for any subset of trades, net of costs,
and standard metrics (annualised return and volatility, Sharpe ratio, maximum drawdown).

Usage:  python -m pairs.performance          # output/final/performance.md, performance_series.pkl

Calendar-time convention: each day, the equal-weighted average daily return of all open trades (cash earns 0
when none is open), compounded within the month. A trade's daily path is rebuilt from the return matrix as in
engine.simulate_pair (buy-and-hold legs from the entry close, accruing on days entry+1 .. exit). This lets us form
series for subsets of trades (e.g. a VIX filter known on the divergence day) and charge costs without changing the
engine; `rebuild_check()` reproduces the engine's open_ew exactly with convention="value".

Daily trade return (judgment call 35):
    "initial" (used here)  P&L per dollar of initial capital, val_d - val_d-1 with val = 1 + V_long - V_short
                           (Gatev, Goetzmann and Rouwenhorst 2006).
    "value"  (engine)      val_d / val_d-1 - 1, the return on the position's current value. It explodes when a
                           short leg rises so far that val approaches 0 (one same-industry trade gives a +295%
                           month in 2000-01), so we do not use it for performance statistics.

Costs (net series): the round-trip cost of a trade (half the closing quoted spread at entry and exit, both legs,
from scripts/costs.py) is charged on its exit day. Quotes exist from 1993, so net series start in 1994.

Strategy returns are returns on capital in long-short positions financed by the short sale, so they are excess
returns: Sharpe ratio = annualised mean / annualised volatility, without subtracting a risk-free rate.
"""
import numpy as np
import pandas as pd

from .config import OUTPUT, PROCESSED

_PANEL = None


def panel():
    global _PANEL
    if _PANEL is None:
        ret = np.load(PROCESSED / "ret.npy", mmap_mode="r")
        dates = np.load(PROCESSED / "dates.npy").astype("datetime64[ns]")
        permnos = np.load(PROCESSED / "permnos.npy")
        _PANEL = (ret, dates, {int(p): k for k, p in enumerate(permnos)})
    return _PANEL


def commodity_panel():
    from .commodity_engine import load_panel
    pan, roots, _, _ = load_panel()
    return pan["ret"], pan["dates"].astype("datetime64[ns]"), {k: k for k in range(len(roots))}


def daily_open(trades: pd.DataFrame, cost: np.ndarray | None = None, pan=None,
               convention: str = "initial") -> pd.DataFrame:
    """Daily equal-weighted return of open trades for this set of trades."""
    ret, dates, col = pan or panel()
    T = len(dates)
    osum, on = np.zeros(T), np.zeros(T)
    i0s = np.searchsorted(dates, trades.entry_date.to_numpy().astype("datetime64[ns]"))
    i1s = np.searchsorted(dates, trades.exit_date.to_numpy().astype("datetime64[ns]"))
    ca = trades.permno_a.map(col).to_numpy()
    cb = trades.permno_b.map(col).to_numpy()
    dirs = trades.direction.to_numpy()
    c = np.zeros(len(trades)) if cost is None else np.nan_to_num(np.asarray(cost, float))
    for k in range(len(trades)):
        i0, i1 = i0s[k], i1s[k]
        if i1 <= i0:
            continue
        a = np.nan_to_num(np.asarray(ret[i0 + 1:i1 + 1, ca[k]], float))
        b = np.nan_to_num(np.asarray(ret[i0 + 1:i1 + 1, cb[k]], float))
        L, S = (a, b) if dirs[k] == 1 else (b, a)
        val = 1.0 + np.cumprod(1 + L) - np.cumprod(1 + S)
        out = (np.diff(np.r_[1.0, val]) if convention == "initial"
               else val / np.r_[1.0, val[:-1]] - 1.0)
        out[-1] -= c[k]
        osum[i0 + 1:i1 + 1] += out
        on[i0 + 1:i1 + 1] += 1
    r = np.where(on > 0, osum / np.maximum(on, 1), 0.0)
    return pd.DataFrame({"r": r, "n": on}, index=pd.DatetimeIndex(dates))


def monthly(trades, cost=None, first="1962-01", last="2024-06", pan=None, convention="initial") -> pd.Series:
    d = daily_open(trades, cost, pan, convention)
    m = (1 + d.r).groupby(d.index.to_period("M")).prod() - 1
    return m[(m.index >= pd.Period(first, "M")) & (m.index <= pd.Period(last, "M"))]


def engine_calendar(tag: str, col: str = "open_ew") -> pd.Series:
    path = OUTPUT / tag / "calendar_returns.csv"
    if path.exists():
        c = pd.read_csv(path, index_col=0)
        c.index = pd.PeriodIndex(c.index, freq="M")
    else:
        c = pd.read_parquet(OUTPUT / "final" / tag / "calendar.parquet")
    return c[col].fillna(0.0)


def metrics(r: pd.Series) -> dict:
    """Monthly returns (decimal) -> annualised performance statistics in %."""
    r = r.dropna()
    g = (1 + r).cumprod()
    dd = g / g.cummax() - 1
    yrs = len(r) / 12
    return {"Months": len(r), "Ann. mean %": 1200 * r.mean(),
            "Ann. compound %": 100 * (g.iloc[-1] ** (1 / yrs) - 1),
            "Ann. vol. %": 100 * np.sqrt(12) * r.std(), "Sharpe": np.sqrt(12) * r.mean() / r.std(),
            "Max drawdown %": 100 * dd.min(), "Worst month %": 100 * r.min(),
            "% months > 0": 100 * (r > 0).mean()}


def drawdown(r: pd.Series) -> pd.Series:
    g = (1 + r.fillna(0)).cumprod()
    return g / g.cummax() - 1


def rebuild_check(tag: str = "oos", first: str = "2009-07", last: str = "2024-06") -> float:
    """Correlation and max abs gap between the rebuilt and the engine's monthly open_ew."""
    tr = pd.read_parquet(OUTPUT / tag / "trades.parquet")
    m = monthly(tr, first=first, last=last, convention="value")
    e = engine_calendar(tag).loc[m.index]
    return float(np.corrcoef(m, e)[0, 1]), float((m - e).abs().max())


def _trades(tag):
    from .config import OUTPUT as O
    path = O / tag / "trades.parquet"
    return pd.read_parquet(path if path.exists() else O / "final" / tag / "trades.parquet")


def strategy_series() -> dict:
    """All monthly series used in the performance table and figures (initial-capital convention)."""
    import sys
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
    import costs
    S = {}
    for key, tag, a, b in [("eq_ins", "baseline", "1962-01", "2008-12"), ("eq_oos", "oos", "2009-01", "2024-06"),
                           ("r_no_util", "r_no_util", "1962-01", "2008-12"),
                           ("r_same_ind", "r_same_ind", "1962-01", "2008-12")]:
        S[key] = monthly(_trades(tag), None, a, b)
    S["eq_ins_value"] = engine_calendar("baseline").loc["1962-01":"2008-12"]      # engine convention, for reference
    S["eq_ins_cc"] = engine_calendar("baseline", "cc").loc["1962-01":"2008-12"]
    S["eq_oos_cc"] = engine_calendar("oos", "cc").loc["2009-01":"2024-06"]
    q = costs.quoted_spreads()
    t_oos = costs.with_costs("oos", q)
    t_oos = t_oos[t_oos.signal_date >= "2009-01-01"]
    S["eq_oos_net"] = monthly(t_oos, t_oos.cost_quoted / 2, "2009-01", "2024-06")
    t_ins = costs.with_costs("baseline", q)
    S["eq_9408_net"] = monthly(t_ins, t_ins.cost_quoted / 2, "1994-01", "2008-12")
    mkt = pd.read_parquet(PROCESSED / "market_daily.parquet")
    vix = mkt.vix.reindex(pd.DatetimeIndex(t_oos.signal_date)).to_numpy()
    hv = t_oos[vix >= 25]
    S["eq_oos_vix"] = monthly(hv, None, "2009-01", "2024-06")
    S["eq_oos_vix_net"] = monthly(hv, hv.cost_quoted / 2, "2009-01", "2024-06")
    S["oos_invested_share_vix"] = float((daily_open(hv).n > 0).loc["2009-01-01":"2024-06-30"].mean())
    f = pd.read_parquet(PROCESSED / "factors_monthly.parquet")
    S["mkt"] = f.mktrf
    S["factors"] = f
    cp = commodity_panel()
    for key in ["cmdty_dist10", "cmdty_fundamental"]:
        S[key] = monthly(_trades(key), None, "1980-01", "2024-06", pan=cp)
    return S


def alpha_ff3(r: pd.Series, f: pd.DataFrame) -> tuple:
    import statsmodels.api as sm
    x = f[["mktrf", "smb", "hml"]].reindex(r.index)
    m = sm.OLS(100 * r.to_numpy(), sm.add_constant(x.to_numpy())).fit(cov_type="HAC", cov_kwds={"maxlags": 6})
    return float(m.params[0]), float(m.tvalues[0])


TABLE = [  # (panel, label, series key, first, last)
    ("A. U.S. equity pairs, top 100, invested capital", "1962–2008 (J&W sample)", "eq_ins", "1962-01", "2008-12"),
    ("A. U.S. equity pairs, top 100, invested capital", "1962–1977", "eq_ins", "1962-01", "1977-12"),
    ("A. U.S. equity pairs, top 100, invested capital", "1978–1993", "eq_ins", "1978-01", "1993-12"),
    ("A. U.S. equity pairs, top 100, invested capital", "1994–2008", "eq_ins", "1994-01", "2008-12"),
    ("A. U.S. equity pairs, top 100, invested capital", "1994–2008, net of costs", "eq_9408_net", "1994-01", "2008-12"),
    ("A. U.S. equity pairs, top 100, invested capital", "2009–2024 (out of sample)", "eq_oos", "2009-01", "2024-06"),
    ("A. U.S. equity pairs, top 100, invested capital", "2009–2024, net of costs", "eq_oos_net", "2009-01", "2024-06"),
    ("A. U.S. equity pairs, top 100, invested capital", "2009–2024, VIX ≥ 25 filter", "eq_oos_vix", "2009-01", "2024-06"),
    ("A. U.S. equity pairs, top 100, invested capital", "2009–2024, VIX ≥ 25 filter, net", "eq_oos_vix_net", "2009-01",
     "2024-06"),
    ("B. Committed capital and variants, U.S. equity", "Committed capital, 1962–2008", "eq_ins_cc", "1962-01", "2008-12"),
    ("B. Committed capital and variants, U.S. equity", "Committed capital, 2009–2024", "eq_oos_cc", "2009-01", "2024-06"),
    ("B. Committed capital and variants, U.S. equity", "Excluding utilities, 1962–2008", "r_no_util", "1962-01", "2008-12"),
    ("B. Committed capital and variants, U.S. equity", "Same-industry pairs, 1962–2008", "r_same_ind", "1962-01", "2008-12"),
    ("C. Commodity futures pairs", "Distance top 10, 1980–2024", "cmdty_dist10", "1980-01", "2024-06"),
    ("C. Commodity futures pairs", "Distance top 10, 2009–2024", "cmdty_dist10", "2009-01", "2024-06"),
    ("C. Commodity futures pairs", "Fundamental spreads, 1980–2024", "cmdty_fundamental", "1980-01", "2024-06"),
    ("D. Benchmark", "U.S. market excess return, 1962–2008", "mkt", "1962-01", "2008-12"),
    ("D. Benchmark", "U.S. market excess return, 2009–2024", "mkt", "2009-01", "2024-06"),
]


def table(S: dict) -> pd.DataFrame:
    rows = []
    for pnl, lab, key, a, b in TABLE:
        r = S[key].loc[a:b]
        rows.append({"panel": pnl, "strategy": lab, **metrics(r)})
    return pd.DataFrame(rows).set_index(["panel", "strategy"])


def main():
    corr, gap = rebuild_check()
    S = strategy_series()
    t = table(S)
    a_init, t_init = alpha_ff3(S["eq_ins"], S["factors"])
    a_val, t_val = alpha_ff3(S["eq_ins_value"], S["factors"])
    S["alpha"] = (a_init, t_init, a_val, t_val)
    pd.to_pickle(S, OUTPUT / "final" / "performance_series.pkl")
    md = ["# Portfolio performance of the pairs strategies", "",
          "Monthly calendar-time returns (average daily P&L per dollar of initial capital across open trades, "
          "compounded; cash earns 0). Ann. mean = 12 × "
          "monthly mean; Ann. compound = geometric; Sharpe = annualised mean / annualised volatility (strategy "
          "returns are excess returns); drawdown on the compounded series. Net = half the closing quoted spread at "
          "entry and exit on both legs, charged on the exit day. VIX filter: only trades whose divergence day has "
          "VIX ≥ 25.", "",
          f"Rebuild check (2009-07..2024-06, all OOS trades vs engine open_ew): correlation {corr:.4f}, max abs "
          f"monthly gap {100 * gap:.3f} pp.", "",
          f"FF3 alpha 1962–2008 (NW 6 lags): initial-capital convention {a_init:.2f}% a month (t {t_init:.2f}); "
          f"engine value convention {a_val:.2f}% (t {t_val:.2f}). Share of days the VIX-filtered strategy has an "
          f"open trade, 2009–2024: {100 * S['oos_invested_share_vix']:.0f}%.", "",
          t.to_markdown(floatfmt=".2f"), ""]
    (OUTPUT / "final" / "performance.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
