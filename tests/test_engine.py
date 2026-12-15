import itertools

import numpy as np
import pytest

from pairs.config import Params
from pairs.engine import portfolio_daily, simulate_pair, top_pairs


def brute_ssd(P, ind, exclude):
    out = []
    for i, j in itertools.combinations(range(P.shape[1]), 2):
        if exclude and np.isfinite(ind[i]) and ind[i] == ind[j]:
            continue
        out.append(((P[:, i] - P[:, j]) ** 2).sum())
    return sorted(out)


@pytest.mark.parametrize("exclude", [False, True])
def test_top_pairs_matches_brute_force(exclude):
    rng = np.random.default_rng(0)
    P = np.cumprod(1 + 0.01 * rng.standard_normal((252, 60)), axis=0)
    ind = rng.integers(1, 6, 60).astype(float)
    ind[:5] = np.nan
    i, j, ssd = top_pairs(P, ind, 20, 'different' if exclude else 'any')
    assert np.allclose(ssd, brute_ssd(P, ind, exclude)[:20])
    assert (i < j).all()
    for a, b, s in zip(i, j, ssd):
        assert np.isclose(((P[:, a] - P[:, b]) ** 2).sum(), s)
        if exclude and np.isfinite(ind[a]):
            assert ind[a] != ind[b]


def _returns_for_prices(prices):
    prices = np.asarray(prices, float)
    return np.r_[prices[0] - 1, prices[1:] / prices[:-1] - 1]


def test_timing_one_day_skip_and_convergence():
    # A diverges up on day 2, stays up, converges on day 6 (spread exactly 0)
    pa = [1.0, 1.0, 1.3, 1.3, 1.2, 1.1, 1.0, 1.0, 1.0, 1.0]
    pb = [1.0] * 10
    rA, rB = _returns_for_prices(pa), _returns_for_prices(pb)
    p = Params()
    out, _, trades = simulate_pair(rA, rB, sigma=0.1, p=p)
    assert len(trades) == 1
    t = trades[0]
    assert t["signal_day"] == 2 and t["entry_day"] == 3     # one-day skip
    assert t["direction"] == -1                               # short the high stock A
    assert t["exit_day"] == 7                                 # converge at 6, exit one day later
    assert t["reason"] == "converged"
    assert out[:4].sum() == 0                                 # no return before/at entry close
    # short A from 1.3 -> 1.0, long B flat: payoff = 0.3/1.3
    assert np.isclose(np.prod(1 + out) - 1, 0.3 / 1.3)
    assert np.isclose(t["ret"], 0.3 / 1.3)


def test_no_skip():
    pa = [1.0, 1.0, 1.3, 1.3, 1.0, 1.0]
    rA, rB = _returns_for_prices(pa), np.zeros(6)
    p = Params(skip_days=0)
    _, _, trades = simulate_pair(rA, rB, 0.1, p)
    assert trades[0]["entry_day"] == 2 and trades[0]["exit_day"] == 4


def test_delisting_forces_close():
    pa = [1.0, 1.3, 1.3, 1.1, 1.05]
    rA = np.r_[_returns_for_prices(pa), [np.nan] * 5]       # A delists after day 4
    rB = np.zeros(10)
    out, _, trades = simulate_pair(rA, rB, 0.1, Params())
    assert trades[-1]["reason"] == "delist" and trades[-1]["exit_day"] == 4
    assert (out[5:] == 0).all()


def test_max_hold_and_fresh_divergence():
    # A jumps and stays up: trade must close at max hold, and not reopen until spread re-enters band
    pa = [1.0, 1.3] + [1.3] * 10 + [1.0] + [1.3] * 3
    rA, rB = _returns_for_prices(pa), np.zeros(len(pa))
    hold_end = np.minimum(np.arange(len(pa)) + 3, len(pa) - 1)
    _, is_open, trades = simulate_pair(rA, rB, 0.1, Params(), hold_end=hold_end)
    assert trades[0]["entry_day"] == 2 and trades[0]["exit_day"] == 5 and trades[0]["reason"] == "max_hold"
    assert trades[1]["signal_day"] == 13           # only after spread came back (day 12)
    assert is_open[3:6].all() and not is_open[2]
    _, _, t2 = simulate_pair(rA, rB, 0.1, Params(require_fresh_divergence=False), hold_end=hold_end)
    assert t2[1]["signal_day"] == 5                # immediately re-signals


def test_signals_only_in_window():
    pa = [1.0] * 6 + [1.3] * 4
    rA, rB = _returns_for_prices(pa), np.zeros(10)
    _, _, trades = simulate_pair(rA, rB, 0.1, Params(), n_signal=5)
    assert trades == []
    _, _, trades = simulate_pair(rA, rB, 0.1, Params(), n_signal=7)
    assert trades[0]["signal_day"] == 6 and trades[0]["entry_day"] == 7


def test_same_industry_mode():
    rng = np.random.default_rng(1)
    P = np.cumprod(1 + 0.01 * rng.standard_normal((100, 30)), axis=0)
    ind = rng.integers(1, 4, 30).astype(float)
    i, j, _ = top_pairs(P, ind, 10, "same")
    assert (ind[i] == ind[j]).all()
    i, j, _ = top_pairs(P, ind, 10, "any", unique_firms=True)
    assert len(set(i) | set(j)) == 20


def test_period_end_close_and_reopen():
    pa = [1.0, 1.3, 1.3, 1.0, 1.0, 1.3, 1.3, 1.3]
    rA, rB = _returns_for_prices(pa), np.zeros(8)
    _, _, trades = simulate_pair(rA, rB, 0.1, Params())
    assert [t["reason"] for t in trades] == ["converged", "data_end"]
    _, _, trades1 = simulate_pair(rA, rB, 0.1, Params(allow_reopen=False))
    assert len(trades1) == 1


def test_no_trade_below_threshold():
    rA = 0.001 * np.ones(20)
    out, _, trades = simulate_pair(rA, np.zeros(20), sigma=1.0, p=Params())
    assert trades == [] and (out == 0).all()


def test_portfolio_daily_weights():
    R = np.array([[0.1, 0.0], [0.1, 0.0]])
    r = portfolio_daily(R, np.array([True, True]))
    assert np.isclose(r[0], 0.05)
    assert np.isclose(r[1], 1.1 * 0.1 / 2.1)               # pair 1 now has weight 1.1
    total = np.prod(1 + r) - 1
    assert np.isclose(total, (1.21 + 1.0) / 2 - 1)        # = buy-and-hold of $1 per pair
    assert np.allclose(portfolio_daily(R, np.array([True, False])), [0.1, 0.1])
    assert (portfolio_daily(R, np.array([False, False])) == 0).all()
