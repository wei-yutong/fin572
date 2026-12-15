"""Central parameters. Every judgment call (implementation choice the paper leaves open) is a field here.

Defaults follow Jacobs & Weber (2015), Section 2 (international setup, p.79-82, applied to the
U.S. in Section 2.2, p.84). "J&W" marks what the paper states; "ours" marks our judgment calls.
"""
from dataclasses import dataclass, asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
RAW = DATA / "raw"            # third-party downloads (Ken French zips)
CRSP_DIR = DATA / "crsp"      # yearly parquet pulls from WRDS
PROCESSED = DATA / "processed"
OUTPUT = ROOT / "output"

WRDS_USER = "yutongwei"


@dataclass
class Params:
    # --- sample ---
    first_trading_month: str = "1962-01"   # J&W: trades Jan 1962 - Dec 2008 (564 calendar months, Table 4B)
    last_trading_month: str = "2008-12"
    exchcd: tuple = (1, 2)                 # J&W: NYSE or AMEX
    shrcd: tuple = (10, 11)                # J&W: common shares

    # --- formation ---
    formation_months: int = 12             # J&W
    trading_months: int = 6                # J&W: "six-month evaluation period"
    n_pairs: int = 100                     # J&W: "monthly top 100 pairs"
    size_quantile: float = 0.5             # J&W: ME > median of the NYSE/AMEX universe
    size_median_universe: str = "all"      # ours: median over all NYSE/AMEX common stocks with ME
    trade_filter: str = "volume"           # J&W: no missing return or zero volume on any formation day
                                           #   ("price": require CRSP prc > 0 instead)
    industry_mode: str = "different"       # J&W baseline: different FF49 industries ("same" / "any": Table 5 checks)
    require_ff49: bool = True              # J&W fn 5: firms must belong to one of the 49 industries
    exclude_utilities: bool = False        # J&W Table 5 robustness
    unique_firms: bool = False             # J&W Table 5 "only different firms": each firm in at most one pair

    # --- trading ---
    trigger_sigma: float = 2.0             # J&W
    sigma_ddof: int = 0                    # ours
    sigma_def: str = "std"                 # ours: "std" of the formation gap, or "rms" = sqrt(mean gap^2) (includes the mean gap)
    converge_band: float = 0.0             # ours: 0 = prices must cross; b > 0 = converged once |gap| <= b * sigma
    hold_from: str = "entry"               # ours: one-month clock starts at "entry" (divergence + 1) or "signal" (divergence day)
    skip_days: int = 1                     # J&W: enter the day after divergence
    skip_applies_to_exit: bool = True      # J&W: exit the day after the crossing
    max_hold_months: int = 1               # J&W: held up to one month (calendar month after entry; ours)
    renormalize_trading: bool = True       # J&W: "Prices are again set to equal unity"
    allow_reopen: bool = True              # J&W: "A pair may trade several times during the evaluation period"
    require_fresh_divergence: bool = True  # ours: after a close, the pair must re-arm before a new signal
    rearm: str = "cross"                   # ours (GGR-style): re-arm once prices cross again; "band" = back inside 2 sigma;
                                           #   "level" = back inside rearm_level * sigma (scripts/gap_analysis.py)
    rearm_level: float = 1.0
    extend_past_period: bool = True        # ours: a trade opened late in the period may run its full month

    # --- delisting ---
    shumway_missing_dlret: float = -0.30   # ours: dlret fill for performance delistings with missing dlret
    shumway_code_range: tuple = (500, 599)

    def to_dict(self):
        return asdict(self)
