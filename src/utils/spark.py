"""Small Spark factory used by tests."""
from pyspark.sql import SparkSession


def get_spark(app_name: str = "retail-lakehouse-tests") -> SparkSession:
    return (
        SparkSession.builder.master("local[2]")
        .appName(app_name)
        .config("spark.sql.shuffle.partitions", "2")
        .config("spark.ui.enabled", "false")
        .getOrCreate()
    )
