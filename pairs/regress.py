"""Pooled event-time regressions in the style of J&W (2015) Tables 6-8.

    y = one-month event-time trade return (in %)
    univariate:    y = a + b * x
    multivariate:  y = b * x + controls + fixed effects (absorbed)

Standard errors are clustered by divergence day (signal_date), as in the paper.
Fixed effects (calendar year, month, weekday, industry-pair) are absorbed by alternating
projections, so the ~1,000 FF49 industry-pair dummies never become a dense matrix.

The small-sample factor is G/(G-1) * (N-1)/(N-K), with K = regressors + absorbed FE levels that are not
nested in the clusters (year/month/weekday are constant within a divergence day; industry pairs are not).
"""
import numpy as np
import pandas as pd

# J&W Table 6 notes: calendar effects, market conditions on the divergence day, firm and pair
# characteristics (Table 3), industry-pair dummies.
MARKET_CONTROLS = ["mkt", "mkt2", "mkt_turn", "smb", "hml", "umd", "strev"]
CALENDAR_FE = ["year", "month", "weekday"]
NESTED_IN_DAY = {"year", "month", "weekday", "signal_date"}


def industry_pair(ind_a: pd.Series, ind_b: pd.Series) -> pd.Series:
    lo, hi = np.minimum(ind_a, ind_b), np.maximum(ind_a, ind_b)
    return (lo * 100 + hi).astype("Int64")


def absorb(M: np.ndarray, codes: list[np.ndarray], tol: float = 1e-9, maxit: int = 500) -> np.ndarray:
    """Residualise the columns of M on all fixed effects (alternating projections)."""
    M = M - M.mean(axis=0)
    if not codes:
        return M
    counts = [np.bincount(c) for c in codes]
    for _ in range(maxit):
        prev = M.copy()
        for c, n in zip(codes, counts):
            sums = np.zeros((len(n), M.shape[1]))
            np.add.at(sums, c, M)
            M = M - (sums / n[:, None])[c]
        if np.max(np.abs(M - prev)) < tol:
            break
    return M


def _cluster_fit(X: np.ndarray, y: np.ndarray, groups: np.ndarray, k_extra: int = 0):
    XtX_inv = np.linalg.pinv(X.T @ X)
    beta = XtX_inv @ X.T @ y
    e = y - X @ beta
    G = groups.max() + 1
    S = np.zeros((G, X.shape[1]))
    np.add.at(S, groups, X * e[:, None])
    N, K = X.shape[0], X.shape[1] + k_extra
    V = (G / (G - 1)) * ((N - 1) / (N - K)) * XtX_inv @ (S.T @ S) @ XtX_inv
    return beta, np.sqrt(np.diag(V)), e


def pooled(df: pd.DataFrame, x: str | list[str], y: str = "ret_pct", controls: list[str] = (),
           fe: list[str] = (), cluster: str = "signal_date") -> pd.DataFrame:
    """Return one row per x variable: coef, t, N, adj_R2 (R2 of the full model incl. FE)."""
    xs = [x] if isinstance(x, str) else list(x)
    cols = xs + list(controls)
    d = df.dropna(subset=[y, *cols, *fe]).copy()
    g = pd.factorize(d[cluster])[0]
    codes = [pd.factorize(d[f])[0] for f in fe]
    if fe:
        Z = absorb(d[[y, *cols]].to_numpy(float), codes)
        yy, X = Z[:, 0], Z[:, 1:]
        k_extra = sum(c.max() for f, c in zip(fe, codes) if f not in NESTED_IN_DAY)
        k_extra += 1  # the intercept absorbed by demeaning
    else:
        yy = d[y].to_numpy(float)
        X = np.column_stack([np.ones(len(d)), d[cols].to_numpy(float)])
        k_extra = 0
    beta, se, e = _cluster_fit(X, yy, g, k_extra)
    off = 0 if fe else 1
    N = len(d)
    yraw = d[y].to_numpy(float)
    r2 = 1 - (e @ e) / ((yraw - yraw.mean()) @ (yraw - yraw.mean()))
    k_tot = X.shape[1] + k_extra + sum(c.max() for f, c in zip(fe, codes) if f in NESTED_IN_DAY)
    adj = 1 - (1 - r2) * (N - 1) / (N - k_tot)
    return pd.DataFrame({"coef": beta[off:off + len(xs)], "t": beta[off:off + len(xs)] / se[off:off + len(xs)],
                         "N": N, "adj_R2": adj}, index=xs)


# Table 3 firm and pair characteristics used as controls (J&W p. 90: "the return difference and the average
# bid-ask spread on the day of pair divergence, the average market capitalization decile and the idiosyncratic
# risk of the pair, as well as within-pair differences of the before mentioned variables"; we use the full
# Table 3 list). Missing values (<1%) are filled with the signal-year median so N matches the univariate test.
PAIR_CONTROLS = [f"{s}_{v}" for v in ["size_dec", "amihud", "turn", "idio", "turn_d", "cs_d", "sp500"]
                 for s in ("avg", "dif")] + ["cum_gap", "retdiff_d"]
CONTROLS = MARKET_CONTROLS + PAIR_CONTROLS


def trade_panel(tag: str = "baseline", first: str = "1962-01-01", last: str = "2008-12-31") -> pd.DataFrame:
    """Trades from output/<tag>/ joined with the daily market table on the divergence day and, if built,
    the trade characteristics (python -m pairs.characteristics trades --tag <tag>)."""
    from .config import OUTPUT, PROCESSED
    tr = pd.read_parquet(OUTPUT / tag / "trades.parquet")
    tc_path = OUTPUT / tag / "trade_chars.parquet"
    if tc_path.exists():
        tc = pd.read_parquet(tc_path).drop(columns=["m0", "rank", "signal_date"])
        assert len(tc) == len(tr), "trade_chars out of date: rebuild it"
        tr = tr.join(tc)
    tr = tr[(tr.signal_date >= first) & (tr.signal_date <= last)].copy()
    tr["ret_pct"] = 100 * tr.ret
    tr["indpair"] = industry_pair(tr.ind_a, tr.ind_b)
    mkt = pd.read_parquet(PROCESSED / "market_daily.parquet")
    tr = tr.merge(mkt, left_on="signal_date", right_index=True, how="left")
    for c in PAIR_CONTROLS:
        if c in tr:
            tr[c] = tr[c].fillna(tr.groupby("year")[c].transform("median"))
    return tr
