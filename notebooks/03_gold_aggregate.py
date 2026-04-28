# Databricks notebook source
# MAGIC %md
# MAGIC # Gold — Curated marts for forecasting and BI

# COMMAND ----------
import dlt
from pyspark.sql import functions as F


@dlt.table(name="gold_daily_demand", comment="One row per (store, sku, date)")
def gold_daily_demand():
    pos = dlt.read("silver_pos")
    return (
        pos.groupBy(F.to_date("txn_ts").alias("d"), "store_id", "sku")
        .agg(
            F.sum("qty").alias("units_sold"),
            F.sum(F.col("qty") * F.col("unit_price")).alias("revenue"),
        )
    )


@dlt.table(name="gold_stock_status", comment="Latest on-hand vs reorder point per SKU")
def gold_stock_status():
    inv = dlt.read("silver_inventory")
    latest = (
        inv.withColumn(
            "rn",
            F.row_number().over(
                F.window("snapshot_date", "1 day").orderBy(F.col("snapshot_date").desc())
            ),
        )
        .filter(F.col("rn") == 1)
        .drop("rn")
    )
    return latest.withColumn("status", F.when(F.col("on_hand") < F.col("reorder_point"), "low").otherwise("ok"))


@dlt.table(name="gold_supplier_lead_time")
def gold_supplier_lead_time():
    return (
        dlt.read("silver_supplier")
        .groupBy("supplier_id")
        .agg(
            F.avg("lead_time_days").alias("avg_lead_days"),
            F.max("lead_time_days").alias("max_lead_days"),
        )
    )
