"""Extension: J&W pairs trading in commodity futures.

Prerequisites: python -m pairs.commodities pull; python -m pairs.commodities build
Usage:  python scripts/commodities.py
Output: output/final/commodities.md, output/final/cmdty_<tag>/{trades,pairs,formation,calendar}.parquet

Same rules as the stock baseline (12-month formation, 6-month trading, 2σ trigger, 1-day skip, exit the day after
crossing or after one month, re-arm on crossing). Differences (ours): universe = contracts with prices on >= 90%
of formation days; pairs may be in the same sector; n_pairs = 10 (vs 100 for stocks; sensitivity 5 and 20).
Returns are local-currency futures excess returns, which are approximately currency-hedged (only the P&L is
exposed to FX), so cross-currency pairs are comparable.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pairs.commodity_engine import FUNDAMENTAL, load_panel, run  # noqa: E402
from pairs.config import OUTPUT, PROCESSED, Params  # noqa: E402
from pairs.regress import pooled  # noqa: E402

OUT = OUTPUT / "final"
PERIODS = {"1980–2024": ("1980-01-01", "2024-12-31"), "1994–2024 (LME in)": ("1994-01-01", "2024-12-31"),
           "1980–2008": ("1980-01-01", "2008-12-31"), "2009–2024": ("2009-01-01", "2024-12-31")}


def ev(t: pd.DataFrame) -> dict:
    if len(t) < 10:
        return {"N": len(t)}
    r = sm.OLS(100 * t.ret.to_numpy(), np.ones(len(t))).fit(
        cov_type="cluster", cov_kwds={"groups": pd.factorize(t.signal_date)[0]})
    return {"N": len(t), "mean %": r.params[0], "t": r.tvalues[0],
            "% conv": 100 * (t.reason == "converged").mean(), "median %": 100 * t.ret.median(),
            "days held": t.days_held.mean()}


def params(n_pairs=10):
    return Params(n_pairs=n_pairs, industry_mode="any", first_trading_month="1980-01", last_trading_month="2024-06")


def save(res, tag):
    d = OUT / f"cmdty_{tag}"
    d.mkdir(parents=True, exist_ok=True)
    res["trades"].to_parquet(d / "trades.parquet", index=False)
    res["pairs"].to_parquet(d / "pairs.parquet", index=False)
    res["formation"].to_parquet(d / "formation.parquet", index=False)
    res["calendar"].to_parquet(d / "calendar.parquet")


def add_carry(tr: pd.DataFrame) -> pd.DataFrame:
    """Carry of the long leg minus the short leg on the divergence day (annualised roll yield)."""
    c = pd.read_parquet(PROCESSED / "cmdty_long.parquet").pivot_table(index="date", columns="root", values="carry")
    c = c.reindex(pd.DatetimeIndex(sorted(set(c.index) | set(tr.signal_date)))).ffill(limit=5)
    ca = c.stack().rename("c")
    get = lambda root, d: ca.reindex(pd.MultiIndex.from_arrays([d, root])).to_numpy()  # noqa: E731
    a = get(tr.root_a, tr.signal_date)
    b = get(tr.root_b, tr.signal_date)
    # direction = +1: long a / short b
    tr["carry_long_minus_short"] = np.where(tr.direction == 1, a - b, b - a)
    return tr


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    panel, roots, sector, meta = load_panel()
    long = pd.read_parquet(PROCESSED / "cmdty_long.parquet")

    # --- data table
    dt = long.groupby("root").agg(first=("date", "min"), last=("date", "max"), days=("ret", "size"),
                                  ann_ret=("ret", lambda r: 100 * 252 * r.mean()),
                                  ann_vol=("ret", lambda r: 100 * np.sqrt(252) * r.std()))
    dt = meta[["name", "sector", "roll"]].join(dt)
    dt["first"], dt["last"] = dt["first"].dt.date, dt["last"].dt.date

    # --- distance pairs
    runs = {k: run(params(k)) for k in (5, 10, 20)}
    for k, r in runs.items():
        save(r, f"dist{k}")
    base = runs[10]
    tr = add_carry(base["trades"].copy())
    rows = {}
    for lab, (a, b) in PERIODS.items():
        t = tr[(tr.signal_date >= a) & (tr.signal_date <= b)]
        rows[f"top 10, {lab}"] = ev(t)
    for k in (5, 20):
        rows[f"top {k}, 1980–2024"] = ev(runs[k]["trades"])
    rows["top 10, same sector"] = ev(tr[tr.same_sector])
    rows["top 10, cross sector"] = ev(tr[~tr.same_sector])
    tdist = pd.DataFrame(rows).T
    form = base["formation"]
    cal = base["calendar"]
    oe = cal.open_ew.dropna()
    nw = sm.OLS(100 * oe.to_numpy(), np.ones(len(oe))).fit(cov_type="HAC", cov_kwds={"maxlags": 6})

    # --- fundamental spreads
    fx = run(params(), fixed=True)
    save(fx, "fundamental")
    ft = add_carry(fx["trades"].copy())
    label = {(a, b): n for a, b, n in FUNDAMENTAL}
    ft["spread"] = [label[(a, b)] for a, b in zip(ft.root_a, ft.root_b)]
    picked = base["pairs"].assign(key=lambda x: [frozenset(k) for k in zip(x.root_a, x.root_b)])
    frows = {}
    for (a, b, name) in FUNDAMENTAL:
        t = ft[ft.spread == name]
        share = picked[picked.key == frozenset((a, b))].m0.nunique()
        avail = fx["pairs"][(fx["pairs"].root_a == a) & (fx["pairs"].root_b == b)].m0.nunique()
        frows[name] = {**ev(t), "in top 10 (% of formations available)": 100 * share / max(avail, 1)}
    frows["All fundamental spreads"] = ev(ft)
    frows["Distance top 10 (same period)"] = ev(tr[tr.signal_date >= ft.signal_date.min()])
    tfund = pd.DataFrame(frows).T

    # --- few-pairs test and carry (pooled regressions, clustered by divergence day)
    form["m0"] = form.m0.astype(str)
    tr["n_eligible"] = tr.m0.astype(str).map(form.set_index("m0").n_eligible)
    tr["ln_n_eligible"] = np.log(tr.n_eligible)
    tr["ret_pct"] = 100 * tr.ret
    tr["fundamental"] = [frozenset(k) in {frozenset((a, b)) for a, b, _ in FUNDAMENTAL} for k in zip(tr.root_a, tr.root_b)]
    tr["fundamental"] = tr.fundamental.astype(float)
    tr["same_sector_f"] = tr.same_sector.astype(float)
    tr["carry_pp"] = 100 * tr.carry_long_minus_short
    reg = pd.concat([pooled(tr, v) for v in ["ln_n_eligible", "same_sector_f", "fundamental", "carry_pp"]])
    reg_m = pooled(tr, ["ln_n_eligible", "same_sector_f", "carry_pp"])
    tr["decade"] = tr.signal_date.dt.year // 10
    tr["year"] = tr.signal_date.dt.year
    reg_fe = pd.concat([pooled(tr, "ln_n_eligible", fe=["decade"]).rename(index={"ln_n_eligible": "ln_n_eligible, decade FE"}),
                        pooled(tr, "ln_n_eligible", fe=["year"]).rename(index={"ln_n_eligible": "ln_n_eligible, year FE"})])

    md = ["# Commodity futures extension", "",
          "Same trading rules as the stock baseline; top 10 pairs from the eligible contracts each month; one-month "
          "event-time returns per trade (%), t clustered by divergence day. Data: Datastream futures via WRDS, own "
          "roll of individual contracts (`pairs/commodities.py`). Signals 1980-01 to 2024-06.", "",
          "## Contracts", "", dt.to_markdown(floatfmt=".1f"), "",
          f"Eligible contracts per formation: min {form.n_eligible.min()}, median {form.n_eligible.median():.0f}, "
          f"max {form.n_eligible.max()} (U.S. stocks: ~858).", "",
          "## Distance-method pairs", "", tdist.to_markdown(floatfmt=".2f"), "",
          f"Calendar time (average of open trades, 1980-2024): {nw.params[0]:.2f}% a month "
          f"(Newey-West t = {nw.tvalues[0]:.2f}). U.S. stocks 1962-2008: 1.03% per trade, 30% converge.", "",
          "## Fundamental spreads (same rules, fixed pairs)", "", tfund.to_markdown(floatfmt=".2f"), "",
          "## Pooled regressions, distance top 10 (univariate rows, then multivariate)", "",
          "ln_n_eligible = log number of eligible contracts in the formation (J&W Table 1B: more eligible assets → "
          "higher profits). carry_pp = carry of the long leg minus the short leg on the divergence day "
          "(annualised, pp): positive means the trade is long the higher roll yield.", "",
          reg.to_markdown(floatfmt=".3f"), "", reg_m.to_markdown(floatfmt=".3f"), "",
          "With time fixed effects the eligible-count effect disappears: the number of contracts grows over time, "
          "so the univariate coefficient is a time trend, not a few-pairs effect.", "",
          reg_fe.to_markdown(floatfmt=".3f"), ""]
    (OUT / "commodities.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
