# Databricks notebook source
# MAGIC %md
# MAGIC # Bronze Ingest — Auto Loader (cloudFiles)
# MAGIC Streams POS, inventory, supplier, weather files into bronze Delta tables.

# COMMAND ----------
from pyspark.sql import functions as F

LANDING = "abfss://landing@retaildata.dfs.core.windows.net"
BRONZE  = "abfss://bronze@retaildata.dfs.core.windows.net"
CHKPT   = f"{BRONZE}/_checkpoints"

SOURCES = {
    "pos":       {"format": "json",    "path": f"{LANDING}/pos/"},
    "inventory": {"format": "parquet", "path": f"{LANDING}/inventory/"},
    "supplier":  {"format": "csv",     "path": f"{LANDING}/supplier/"},
    "weather":   {"format": "json",    "path": f"{LANDING}/weather/"},
}

# COMMAND ----------
def ingest(name: str, fmt: str, source_path: str) -> None:
    bronze_path = f"{BRONZE}/{name}"
    chkpt = f"{CHKPT}/{name}"

    df = (
        spark.readStream.format("cloudFiles")
        .option("cloudFiles.format", fmt)
        .option("cloudFiles.schemaLocation", f"{chkpt}/schema")
        .option("cloudFiles.inferColumnTypes", "true")
        .load(source_path)
        .withColumn("_ingested_at", F.current_timestamp())
        .withColumn("_source_file", F.col("_metadata.file_path"))
    )

    (
        df.writeStream.format("delta")
        .option("checkpointLocation", chkpt)
        .option("mergeSchema", "true")
        .outputMode("append")
        .trigger(availableNow=True)
        .start(bronze_path)
        .awaitTermination()
    )
    print(f"Ingested {name} -> {bronze_path}")

# COMMAND ----------
for name, cfg in SOURCES.items():
    ingest(name, cfg["format"], cfg["path"])
