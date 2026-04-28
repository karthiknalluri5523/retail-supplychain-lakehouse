# Databricks notebook source
# MAGIC %md
# MAGIC # Demand forecast — XGBoost + MLflow
# MAGIC Trains a per-(store, sku) demand model using lag/rolling features and weather.

# COMMAND ----------
from __future__ import annotations

import argparse

import mlflow
import mlflow.xgboost
import numpy as np
import pandas as pd
import xgboost as xgb
from sklearn.metrics import mean_absolute_percentage_error
from sklearn.model_selection import TimeSeriesSplit

from src.features.build_features import build_demand_features

EXPERIMENT = "/Shared/retail-demand-forecast"


def train(df: pd.DataFrame) -> dict:
    feats = build_demand_features(df)
    X = feats.drop(columns=["d", "store_id", "sku", "units_sold"])
    y = feats["units_sold"]

    tscv = TimeSeriesSplit(n_splits=4)
    fold_mapes = []

    mlflow.set_experiment(EXPERIMENT)
    with mlflow.start_run():
        params = dict(
            n_estimators=400,
            max_depth=6,
            learning_rate=0.05,
            subsample=0.9,
            colsample_bytree=0.9,
            objective="reg:squarederror",
            tree_method="hist",
        )
        mlflow.log_params(params)

        last_model = None
        for fold, (tr, va) in enumerate(tscv.split(X)):
            model = xgb.XGBRegressor(**params)
            model.fit(X.iloc[tr], y.iloc[tr])
            preds = np.clip(model.predict(X.iloc[va]), 0, None)
            mape = mean_absolute_percentage_error(y.iloc[va], preds)
            mlflow.log_metric("mape", mape, step=fold)
            fold_mapes.append(mape)
            last_model = model

        avg_mape = float(np.mean(fold_mapes))
        mlflow.log_metric("mape_mean", avg_mape)
        mlflow.xgboost.log_model(last_model, artifact_path="model", registered_model_name="retail_demand_xgb")
        return {"mape_mean": avg_mape, "folds": fold_mapes}


# COMMAND ----------
def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample", action="store_true", help="Use included CSV sample")
    parser.add_argument("--gold", default=None, help="Path to gold_daily_demand Delta table")
    args = parser.parse_args()

    if args.sample:
        df = pd.DataFrame(
            {
                "d": pd.date_range("2025-01-01", periods=120),
                "store_id": ["DFW01"] * 120,
                "sku": ["SKU-100"] * 120,
                "units_sold": np.random.poisson(lam=50, size=120),
            }
        )
    else:
        df = (
            spark.read.format("delta").load(args.gold).toPandas()  # noqa: F821
        )
    metrics = train(df)
    print(metrics)


if __name__ == "__main__":
    main()
