"""Tools the agent can call: SQL execution against the gold layer + simple search."""
from __future__ import annotations

from langchain_core.tools import tool

# Whitelisted gold tables. The agent must restrict queries to these.
ALLOWED_TABLES = {"gold_daily_demand", "gold_stock_status", "gold_supplier_lead_time"}

# In a real deployment this would be a Databricks SQL connection.
# Kept as a no-op stub so the repo runs without secrets.
_SAMPLE_DATA = {
    "gold_stock_status": [
        {"store_id": "DFW01", "sku": "SKU-100",
         "on_hand": 12, "reorder_point": 25, "status": "low"},
        {"store_id": "DFW01", "sku": "SKU-200",
         "on_hand": 80, "reorder_point": 30, "status": "ok"},
    ]
}


def _is_safe(sql: str) -> bool:
    s = sql.strip().lower()
    if not s.startswith("select"):
        return False
    forbidden = (";", "--", "drop", "delete", "update", "insert", "alter", "grant")
    return not any(tok in s for tok in forbidden)


@tool
def run_gold_sql(sql: str) -> list[dict]:
    """Run a read-only SQL query against the gold layer. Returns up to 200 rows."""
    if not _is_safe(sql):
        return [{"error": "Only single SELECT queries against gold tables are allowed."}]
    if not any(t in sql for t in ALLOWED_TABLES):
        return [{"error": f"Query must reference one of: {sorted(ALLOWED_TABLES)}"}]
    # Stubbed result.
    for table, rows in _SAMPLE_DATA.items():
        if table in sql:
            return rows[:200]
    return []


@tool
def list_tables() -> list[str]:
    """List the available gold tables."""
    return sorted(ALLOWED_TABLES)
