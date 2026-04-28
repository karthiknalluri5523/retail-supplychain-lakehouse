# Databricks notebook source
# MAGIC %md
# MAGIC # Silver — Delta Live Tables
# MAGIC Cleans bronze, enforces expectations, conforms to silver schemas.

# COMMAND ----------
import dlt
from pyspark.sql import functions as F


@dlt.table(name="silver_pos", comment="Cleaned POS transactions")
@dlt.expect_or_drop("valid_qty", "qty > 0")
@dlt.expect_or_drop("valid_price", "unit_price >= 0")
def silver_pos():
    return (
        dlt.read_stream("bronze_pos")
        .withColumn("txn_ts", F.to_timestamp("txn_ts"))
        .withColumn("store_id", F.upper(F.trim("store_id")))
        .dropDuplicates(["txn_id"])
    )


@dlt.table(name="silver_inventory")
@dlt.expect_or_drop("on_hand_non_negative", "on_hand >= 0")
def silver_inventory():
    return (
        dlt.read_stream("bronze_inventory")
        .withColumn("snapshot_date", F.to_date("snapshot_date"))
        .withColumn("sku", F.upper(F.trim("sku")))
    )


@dlt.table(name="silver_supplier")
def silver_supplier():
    return (
        dlt.read_stream("bronze_supplier")
        .withColumn("lead_time_days", F.col("lead_time_days").cast("int"))
        .withColumn("supplier_id", F.upper(F.trim("supplier_id")))
    )


@dlt.table(name="silver_weather")
def silver_weather():
    return (
        dlt.read_stream("bronze_weather")
        .withColumn("obs_date", F.to_date("obs_date"))
        .withColumn("region", F.upper(F.trim("region")))
    )
