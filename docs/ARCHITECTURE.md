# Architecture

## Layers

1. **Bronze** — raw, append-only Delta tables. Auto Loader (`cloudFiles`) handles schema inference and incremental discovery of new files for each source (POS, inventory, supplier, weather).
2. **Silver** — Delta Live Tables with `@dlt.expect_or_drop` quality gates. Conformed types, deduped, casing normalised.
3. **Gold** — three curated marts:
   - `gold_daily_demand`  — units sold + revenue per (store, sku, date).
   - `gold_stock_status`  — latest on-hand, reorder point, status.
   - `gold_supplier_lead_time` — avg/max supplier lead times.

## ML

- Per-(store, sku) demand model trained with `notebooks/04_forecast_train.py`.
- Features: calendar, lags `[1, 7, 14]`, rolling mean/std `[7, 14, 28]`, weather joins (omitted in skeleton for brevity).
- Validation: `TimeSeriesSplit(n=4)` MAPE, mean across folds.
- Tracking: MLflow experiment `/Shared/retail-demand-forecast`, registered as `retail_demand_xgb`.

## Agent

- `create_react_agent(Claude 3.5 Sonnet, tools=[run_gold_sql, list_tables])`.
- `run_gold_sql` is sandboxed: read-only, single-SELECT, restricted to `gold_*` tables. Other operations are rejected before reaching the warehouse.
- System prompt forbids out-of-scope answers and requires citing the queried table(s).

## CI / Deployment

- `databricks bundle deploy` packages notebooks + jobs + clusters.
- GitHub Actions runs lint and pytest on every PR. Production promotion requires a green main build.
- Unity Catalog enforces table-level ACLs across dev/stage/prod schemas.

## Why this design over a single notebook

- Bronze→Silver→Gold separation makes lineage obvious in Unity Catalog and reruns cheap.
- Pulling the agent into `src/agent` (not a notebook) makes it unit-testable and CI-validated.
- DLT `@dlt.expect_*` puts data quality next to the transformation so schema drift surfaces immediately.
