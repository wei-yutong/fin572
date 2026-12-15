"""Out-of-sample transfer of the Table 7 VIX test (2009-2024).

Prerequisite: python -m pairs.characteristics trades --tag oos  (and --tag baseline)
Usage:  python scripts/table7_vix_oos.py
Output: output/final/vix_oos.md

The test is the one in scripts/table7.py, Panel A, multivariate column, unchanged:
  dummy  = 1 if the divergence-day VIX is in the top quintile of that calendar year's daily VIX values,
           0 if in the bottom quintile; middle three quintiles excluded (top_bottom in table7.py);
  y      = one-month event-time return per trade (%);
  controls = market conditions on the divergence day + Table 3 firm/pair characteristics (CONTROLS);
  FE     = year, month, weekday, FF49 industry pair;
  t      = clustered by divergence day.
A second definition, top quintile vs. the rest (dummy = 0 for the other four quintiles, all trades kept), is
reported alongside with everything else unchanged.
Only the trade sample changes (output/oos, signals 2009-01..2024-06). The in-sample row is recomputed here
with the same code so both rows come from one run.
"""
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from pairs.config import OUTPUT, PROCESSED  # noqa: E402
from pairs.regress import CONTROLS, pooled, trade_panel  # noqa: E402
from table7 import FE, top_bottom  # noqa: E402

SAMPLES = {"1990-2008 (in sample)": ("baseline", "1990-01-01", "2008-12-31"),
           "2009-2024 (out of sample)": ("oos", "2009-01-01", "2024-12-31")}


# row-label prefix -> dummy rule; the Table 7 rows keep the bare sample label
DEFS = {"": top_bottom,
        "Top vs. rest, ": lambda pct: (pct > 0.8).astype(float)}


def vix_dummy(d: pd.DataFrame, rule=top_bottom) -> pd.Series:
    v = pd.read_parquet(PROCESSED / "market_daily.parquet").vix.dropna()
    q = pd.Series(rule(v.groupby(v.index.year).rank(pct=True).to_numpy()), index=v.index)
    return d.signal_date.map(q)


def main():
    rows = []
    for dname, rule in DEFS.items():
        for lab, (tag, first, last) in SAMPLES.items():
            d = trade_panel(tag, first, last)
            d["vix_top"] = vix_dummy(d, rule)
            r = pooled(d, "vix_top", controls=CONTROLS, fe=FE).iloc[0]
            rows.append({"sample": dname + lab, "trades": int(r.N),
                         "of which top quintile": int(d.vix_top.eq(1).sum()),
                         "coef (pp)": r.coef, "t": r.t, "adj R2": r.adj_R2})
    t = pd.DataFrame(rows).set_index("sample")
    md = ["# VIX top quintile on the divergence day: in sample vs. out of sample", "",
          "Table 7 Panel A multivariate test: dummy = 1 for the top within-year quintile of daily VIX on the "
          "divergence day, 0 for the bottom quintile (Table 7; middle quintiles excluded) or for the other four "
          "quintiles (top vs. the rest); controls = market conditions and Table 3 "
          "firm/pair characteristics on the divergence day; year, month, weekday and FF49 industry-pair FE; "
          "t clustered by divergence day. % per trade. Unprefixed rows: top vs. bottom (Table 7).", "",
          t.to_markdown(floatfmt=".2f"), ""]
    out = OUTPUT / "final"
    out.mkdir(parents=True, exist_ok=True)
    (out / "vix_oos.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
