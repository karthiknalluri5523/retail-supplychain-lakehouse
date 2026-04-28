import numpy as np
import pandas as pd

from src.features.build_features import build_demand_features


def _sample_df(n: int = 60) -> pd.DataFrame:
    rng = np.random.default_rng(42)
    return pd.DataFrame(
        {
            "d": pd.date_range("2025-01-01", periods=n),
            "store_id": ["DFW01"] * n,
            "sku": ["SKU-100"] * n,
            "units_sold": rng.poisson(50, size=n),
        }
    )


def test_features_have_lags_and_rolling():
    feats = build_demand_features(_sample_df())
    for col in ["units_lag_1", "units_lag_7", "units_rmean_7", "units_rstd_28"]:
        assert col in feats.columns


def test_no_nans_after_build():
    feats = build_demand_features(_sample_df())
    assert feats.isna().sum().sum() == 0


def test_calendar_features():
    feats = build_demand_features(_sample_df())
    assert feats["dow"].between(0, 6).all()
    assert feats["is_weekend"].isin([0, 1]).all()
