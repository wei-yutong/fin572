"""The FE-absorbing clustered regression must match statsmodels with explicit dummies."""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from pairs.regress import pooled


def _data(n=3000, seed=0):
    rng = np.random.default_rng(seed)
    day = rng.integers(0, 300, n)
    d = pd.DataFrame({"signal_date": day, "year": day // 60, "indpair": rng.integers(0, 40, n),
                      "x": rng.normal(size=n), "c": rng.normal(size=n)})
    d["ret_pct"] = 0.5 * d.x - 0.2 * d.c + 0.1 * d.year + 0.05 * d.indpair % 7 + rng.normal(size=n) \
        + rng.normal(size=300)[day]
    return d


def test_univariate_matches_statsmodels():
    d = _data()
    ours = pooled(d, "x")
    ref = smf.ols("ret_pct ~ x", d).fit(cov_type="cluster", cov_kwds={"groups": d.signal_date})
    assert np.isclose(ours.loc["x", "coef"], ref.params["x"])
    assert np.isclose(ours.loc["x", "t"], ref.tvalues["x"], rtol=1e-6)
    assert np.isclose(ours.loc["x", "adj_R2"], ref.rsquared_adj)


def test_absorbed_fe_matches_dummies():
    d = _data()
    ours = pooled(d, "x", controls=["c"], fe=["year", "indpair"])
    ref = smf.ols("ret_pct ~ x + c + C(year) + C(indpair)", d).fit(
        cov_type="cluster", cov_kwds={"groups": d.signal_date})
    assert np.isclose(ours.loc["x", "coef"], ref.params["x"], rtol=1e-6)
    assert np.isclose(ours.loc["x", "adj_R2"], ref.rsquared_adj, rtol=1e-6)
    # statsmodels counts every dummy in K; we drop cluster-nested FE (year) from the dof correction,
    # as reghdfe does, so t differs only by that factor
    assert abs(ours.loc["x", "t"] / ref.tvalues["x"] - 1) < 0.01
