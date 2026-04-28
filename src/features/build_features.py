"""Feature engineering for the demand-forecast model."""
from __future__ import annotations

import pandas as pd


def build_demand_features(df: pd.DataFrame) -> pd.DataFrame:
    """Given (d, store_id, sku, units_sold), return a feature matrix.

    Adds calendar features and lag/rolling stats. Sorted by date so the
    splits in `TimeSeriesSplit` are honest.
    """
    df = df.copy()
    df["d"] = pd.to_datetime(df["d"])
    df = df.sort_values(["store_id", "sku", "d"]).reset_index(drop=True)

    df["dow"] = df["d"].dt.dayofweek
    df["month"] = df["d"].dt.month
    df["is_weekend"] = (df["dow"] >= 5).astype(int)

    grp = df.groupby(["store_id", "sku"], group_keys=False)
    for lag in (1, 7, 14):
        df[f"units_lag_{lag}"] = grp["units_sold"].shift(lag)
    for window in (7, 14, 28):
        df[f"units_rmean_{window}"] = (
            grp["units_sold"].shift(1).rolling(window).mean()
        )
        df[f"units_rstd_{window}"] = (
            grp["units_sold"].shift(1).rolling(window).std()
        )

    df = df.dropna().reset_index(drop=True)
    return df
