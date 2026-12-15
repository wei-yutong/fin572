"""Distance-method pairs trading engine following Jacobs & Weber (2015) / GGR (2006).

Timing convention
-----------------
Portfolio m0 is formed on the last trading day of month m0-1 from the 12 months
[m0-12, m0-1]. Divergence signals can occur on any day of months [m0, m0+5].

Pair mechanics (all at daily closes)
------------------------------------
* Normalised price index P = cumprod(1 + ret) (total return). Distance = mean squared
  difference of the indices (J&W eq. 1); ranking is identical to the SSD.
* In the trading period both indices restart at 1 (J&W p.79). Spread s = P_A - P_B.
* Divergence at close d when |s_d| > 2 sigma (sigma = std of the formation-period spread).
  The position is opened at close d+1 (one-day skip): long the cheap leg, short the rich leg,
  $1 each, buy-and-hold.
* Exit at close of the day after the spread crosses zero ("converged"), or when one month
  has passed since entry ("max_hold"), or the last day either leg has data ("delist").
* Trade return (event time) = V_long - V_short, i.e. the payoff per $1 long/$1 short.
* Daily pair return = change in pair value (1 + V_long - V_short) / previous value; 0 when flat.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import Params

UTILITIES_FF49 = 31   # "Util" in Siccodes49


# ----------------------------------------------------------------------------- formation
def top_pairs(P: np.ndarray, ind: np.ndarray, n_pairs: int, industry_mode: str = "different",
              unique_firms: bool = False):
    """Closest pairs from a T x n matrix of normalised prices.

    SSD_ij = |p_i|^2 + |p_j|^2 - 2 p_i'p_j  (one Gram matrix gives every pair).
    industry_mode: "different" (exclude same FF49), "same" (only same FF49), "any".
    NaN industries never count as "same". Returns (i, j, ssd) sorted by ssd, i < j.
    """
    sq = np.einsum("ij,ij->j", P, P)
    D = sq[:, None] + sq[None, :] - 2.0 * (P.T @ P)
    n = D.shape[0]
    D[np.tril_indices(n)] = np.inf
    if industry_mode != "any":
        known = np.isfinite(ind)
        same = (ind[:, None] == ind[None, :]) & known[:, None] & known[None, :]
        D[same if industry_mode == "different" else ~same] = np.inf
    flat = D.ravel()
    n_finite = int(np.isfinite(flat).sum())
    if n_finite == 0:
        return np.array([], int), np.array([], int), np.array([])
    if not unique_firms:
        k = min(n_pairs, n_finite)
        cand = np.argpartition(flat, k - 1)[:k]
        cand = cand[np.argsort(flat[cand], kind="stable")]
    else:  # greedy: walk pairs by distance, skip firms already used
        k = min(n_finite, max(50 * n_pairs, 10000))
        cand = np.argpartition(flat, k - 1)[:k]
        cand = cand[np.argsort(flat[cand], kind="stable")]
        used, keep = set(), []
        for c in cand:
            a, b = divmod(int(c), n)
            if a in used or b in used or not np.isfinite(flat[c]):
                continue
            used.update((a, b))
            keep.append(c)
            if len(keep) == n_pairs:
                break
        cand = np.array(keep, dtype=int)
    i, j = np.unravel_index(cand, D.shape)
    return i, j, np.maximum(flat[cand], 0.0)


# ----------------------------------------------------------------------------- trading
def simulate_pair(rA: np.ndarray, rB: np.ndarray, sigma: float, p: Params,
                  hold_end: np.ndarray | None = None, n_signal: int | None = None,
                  scaleA: float = 1.0, scaleB: float = 1.0):
    """Trade one pair.

    rA, rB   : daily returns from the first trading-period day (NaN = no observation).
               May extend past the trading period so late trades can run their full month.
    hold_end : hold_end[e] = last day index a trade entered at e may be held (max holding period).
               None = no maximum.
    n_signal : divergences are only recognised on days < n_signal (the trading period).
    Returns (daily pair returns, open mask, trades). open mask is True on days whose return
    belongs to an open position. Trade days are indices into rA.
    """
    D = len(rA)
    n_signal = D if n_signal is None else n_signal
    out = np.zeros(D)
    is_open = np.zeros(D, bool)
    trades: list[dict] = []
    va, vb = np.isfinite(rA), np.isfinite(rB)
    if not va.any() or not vb.any():
        return out, is_open, trades
    last = min(D - 1 - int(np.argmax(va[::-1])), D - 1 - int(np.argmax(vb[::-1])))
    data_end = last < D - 1
    a, b = np.nan_to_num(rA), np.nan_to_num(rB)
    s = scaleA * np.cumprod(1 + a) - scaleB * np.cumprod(1 + b)
    thresh = p.trigger_sigma * sigma
    band = p.converge_band * sigma
    skip_in = p.skip_days
    skip_out = p.skip_days if p.skip_applies_to_exit else 0

    last_sign = 0.0
    pos, pending, armed = 0, None, True     # pending = (action, exec_day, direction, signal_day)
    VL = VS = val = 1.0
    cur: dict | None = None
    h_end = D

    def _open(d, direction, sig_day):
        nonlocal pos, VL, VS, val, cur, h_end, armed
        pos, VL, VS, val = direction, 1.0, 1.0, 1.0
        clock = sig_day if p.hold_from == "signal" else d
        h_end = int(hold_end[clock]) if hold_end is not None else D
        armed = not p.require_fresh_divergence
        cur = dict(signal_day=sig_day, entry_day=d, direction=direction,
                   spread_at_signal=s[sig_day], sigma=sigma)

    def _close(d, reason):
        nonlocal pos, cur, pending
        nonlocal last_sign
        last_sign = np.sign(s[d])
        cur.update(exit_day=d, reason=reason, ret=val - 1.0)
        trades.append(cur)
        pos, cur, pending = 0, None, None

    for d in range(last + 1):
        if pos != 0:
            rl, rs = (a[d], b[d]) if pos == 1 else (b[d], a[d])
            VL *= 1 + rl
            VS *= 1 + rs
            new_val = 1.0 + VL - VS
            out[d] = new_val / val - 1.0
            is_open[d] = True
            val = new_val

        if pending is not None and pending[1] == d:
            action, _, direction, sig_day = pending
            pending = None
            if action == "open" and d < last:
                _open(d, direction, sig_day)
            elif action == "close":
                _close(d, "converged")

        if pos != 0 and d >= h_end:
            _close(d, "max_hold")
        if d == last:
            if pos != 0:
                _close(d, "delist" if data_end else "data_end")
            break

        if pos == 0 and not armed:
            if p.rearm == "band" and abs(s[d]) <= thresh:
                armed = True
            elif p.rearm == "cross" and (s[d] == 0 or np.sign(s[d]) != last_sign):
                armed = True
            elif p.rearm == "level" and abs(s[d]) <= p.rearm_level * sigma:
                armed = True
        if pending is None:
            if (pos == 0 and armed and d < n_signal and abs(s[d]) > thresh
                    and (p.allow_reopen or not trades)):
                direction = -1 if s[d] > 0 else 1
                if skip_in == 0:
                    _open(d, direction, d)
                else:
                    pending = ("open", d + skip_in, direction, d)
            elif pos != 0 and ((pos == -1 and s[d] <= band) or (pos == 1 and s[d] >= -band)):
                if skip_out == 0:
                    _close(d, "converged")
                else:
                    pending = ("close", min(d + skip_out, h_end), pos, d)
                    if pending[1] == d:
                        _close(d, "converged")
    return out, is_open, trades


def portfolio_daily(pair_rets: np.ndarray, use: np.ndarray) -> np.ndarray:
    """GGR value-weighted daily return of the pairs in `use` (each starts with $1, profits reinvested)."""
    R = pair_rets[:, use]
    if R.shape[1] == 0:
        return np.zeros(pair_rets.shape[0])
    V = np.cumprod(1 + R, axis=0)
    Vprev = np.vstack([np.ones((1, R.shape[1])), V[:-1]])
    return (Vprev * R).sum(1) / Vprev.sum(1)


# ----------------------------------------------------------------------------- driver
class Engine:
    def __init__(self, panel: dict, ff49_lut: np.ndarray, p: Params = Params()):
        self.p = p
        self.dates = panel["dates"]
        self.months = panel["months"]
        self.permnos = panel["permnos"]
        self.ret = panel["ret"]
        self.screen = panel["volpos"] if p.trade_filter == "volume" else panel["traded"]
        self.me_m, self.ex_m, self.sh_m, self.sic_m = (panel[k] for k in ["me_m", "exchcd_m", "shrcd_m", "siccd_m"])
        self.lut = ff49_lut
        T = len(self.dates)
        self.day_month = np.searchsorted(self.months, self.dates)
        self.month_start = np.searchsorted(self.day_month, np.arange(len(self.months) + 1))
        self.month_label = pd.DatetimeIndex(self.months).to_period("M")
        # last day index a trade entered on day e may be held: last trading day <= date_e + k months
        di = pd.DatetimeIndex(self.dates)
        limit = (di + pd.DateOffset(months=p.max_hold_months)).values
        self.hold_end_abs = np.minimum(np.searchsorted(self.dates, limit, side="right") - 1, T - 1)
        # calendar-time accumulators over all open trades
        self.open_sum = np.zeros(T)
        self.open_n = np.zeros(T, dtype=np.int64)

    def month_idx(self, label: str) -> int:
        return int(self.month_label.get_loc(pd.Period(label, "M")))

    def universe(self, fe: int, f0: int, f1: int):
        p = self.p
        listed = np.isin(self.ex_m[fe], p.exchcd) & np.isin(self.sh_m[fe], p.shrcd)
        me = self.me_m[fe]
        base = listed & np.isfinite(me) & (me > 0)
        full = self.screen[f0:f1].all(axis=0)
        ref = base if p.size_median_universe == "all" else base & full
        cut = np.quantile(me[ref], p.size_quantile)
        sic = self.sic_m[fe].astype(int)
        ind = np.where((sic > 0) & (sic < 10000), self.lut[np.clip(sic, 0, 9999)], np.nan)
        ok = base & full & (me > cut)
        n_before_ind = int(ok.sum())
        if p.require_ff49:
            ok &= np.isfinite(ind)
        if p.exclude_utilities:
            ok &= ind != UTILITIES_FF49
        cols = np.flatnonzero(ok)
        return cols, ind[cols], dict(n_listed=int(base.sum()), n_full=int((base & full).sum()),
                                     n_size=n_before_ind, n_eligible=int(ok.sum()), me_cut=float(cut))

    def select_pairs(self, P: np.ndarray, ind: np.ndarray, cols: np.ndarray):
        """Indices (into cols) of the pairs to trade and their SSD. Subclasses may override (e.g. fixed pairs)."""
        p = self.p
        return top_pairs(P, ind, p.n_pairs, p.industry_mode, p.unique_firms)

    def run_portfolio(self, m0: int):
        p = self.p
        f0 = self.month_start[m0 - p.formation_months]
        f1 = self.month_start[m0]
        t1 = self.month_start[min(m0 + p.trading_months, len(self.months))]
        ext = (self.month_start[min(m0 + p.trading_months + p.max_hold_months + 1, len(self.months))]
               if p.extend_past_period else t1)
        fe = m0 - 1
        cols, ind, info = self.universe(fe, f0, f1)
        info["m0"] = str(self.month_label[m0])
        if len(cols) < 2:
            return None
        P = np.cumprod(1 + self.ret[f0:f1, cols].astype(np.float64), axis=0)
        ii, jj, ssd = self.select_pairs(P, ind, cols)

        Rt = self.ret[f1:ext][:, cols].astype(np.float64)
        D, K, W = Rt.shape[0], len(ii), t1 - f1
        hold_end = self.hold_end_abs[f1:ext] - f1
        pair_rets = np.zeros((D, K))
        pairs_rows, trade_rows = [], []
        for k, (i, j) in enumerate(zip(ii, jj)):
            gap = P[:, i] - P[:, j]
            sigma = (float(np.sqrt(np.mean(gap ** 2))) if p.sigma_def == "rms"
                     else float(np.std(gap, ddof=p.sigma_ddof)))
            sA, sB = (1.0, 1.0) if p.renormalize_trading else (P[-1, i], P[-1, j])
            out, is_open, trades = simulate_pair(Rt[:, i], Rt[:, j], sigma, p, hold_end, W, sA, sB)
            pair_rets[:, k] = out
            self.open_sum[f1:ext] += out
            self.open_n[f1:ext] += is_open
            pa, pb = int(self.permnos[cols[i]]), int(self.permnos[cols[j]])
            pairs_rows.append(dict(m0=info["m0"], rank=k + 1, permno_a=pa, permno_b=pb, ssd=ssd[k],
                                   dist=ssd[k] / P.shape[0], sigma=sigma, ind_a=ind[i], ind_b=ind[j],
                                   n_trades=len(trades)))
            for t in trades:
                sd = t["signal_day"]
                trade_rows.append(dict(
                    m0=info["m0"], rank=k + 1, permno_a=pa, permno_b=pb, ind_a=ind[i], ind_b=ind[j],
                    signal_date=self.dates[f1 + sd], entry_date=self.dates[f1 + t["entry_day"]],
                    exit_date=self.dates[f1 + t["exit_day"]], direction=t["direction"],
                    reason=t["reason"], ret=t["ret"], days_held=t["exit_day"] - t["entry_day"],
                    spread_at_signal=t["spread_at_signal"], sigma=t["sigma"],
                    retdiff_signal_day=abs(np.nan_to_num(Rt[sd, i]) - np.nan_to_num(Rt[sd, j]))))

        # GGR committed / employed capital, within the 6-month window only
        win = pair_rets[:W]
        traded_any = win.any(axis=0) | np.array([r["n_trades"] > 0 for r in pairs_rows], bool)
        r_cc = portfolio_daily(win, np.ones(K, bool))
        r_ec = portfolio_daily(win, traded_any)
        pm = (pd.DataFrame({"month_idx": self.day_month[f1:t1], "cc": r_cc, "ec": r_ec})
              .groupby("month_idx")[["cc", "ec"]].agg(lambda x: np.prod(1 + x) - 1))
        pm.index = self.month_label[pm.index]
        pm.index.name = "month"
        pm["m0"] = info["m0"]
        info.update(n_pairs=K, n_pairs_traded=int(traded_any.sum()), n_trades=len(trade_rows))
        return pm.reset_index(), pairs_rows, trade_rows, info

    def run(self, first: str | None = None, last: str | None = None, verbose: bool = True):
        p = self.p
        first = first or p.first_trading_month
        last = last or p.last_trading_month
        self.open_sum[:] = 0
        self.open_n[:] = 0
        a = max(self.month_idx(first) - p.trading_months + 1, p.formation_months)
        b = self.month_idx(last)
        pm_all, pairs_all, trades_all, infos = [], [], [], []
        for m0 in range(a, b + 1):
            res = self.run_portfolio(m0)
            if res is None:
                continue
            pm, pr, tr, info = res
            pm_all.append(pm)
            pairs_all += pr
            trades_all += tr
            infos.append(info)
            if verbose and (m0 - a) % 60 == 0:
                print(f"  {info['m0']}: {info['n_eligible']} stocks, {info['n_trades']} trades", flush=True)
        lo, hi = pd.Period(first, "M"), pd.Period(last, "M")
        port_month = pd.concat(pm_all, ignore_index=True)
        port_month = port_month[(port_month.month >= lo) & (port_month.month <= hi)]
        cal = port_month.groupby("month").agg(cc=("cc", "mean"), ec=("ec", "mean"), n_portfolios=("m0", "size"))
        # equal-weighted average of all open trades each day (cash at 0 when nothing is open)
        daily_open = np.where(self.open_n > 0, self.open_sum / np.maximum(self.open_n, 1), 0.0)
        ot = (pd.DataFrame({"m": self.month_label[self.day_month], "r": daily_open, "n": self.open_n})
              .groupby("m").agg(open_ew=("r", lambda x: np.prod(1 + x) - 1), avg_open_trades=("n", "mean")))
        cal = cal.join(ot)
        trades = pd.DataFrame(trades_all)
        trades = trades[(trades.signal_date >= np.datetime64(lo.start_time)) &
                        (trades.signal_date <= np.datetime64(hi.end_time))].reset_index(drop=True)
        return dict(calendar=cal, port_month=port_month, pairs=pd.DataFrame(pairs_all),
                    trades=trades, formation=pd.DataFrame(infos))
