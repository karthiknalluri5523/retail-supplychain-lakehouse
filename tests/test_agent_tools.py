from src.agent.tools import _is_safe, run_gold_sql


def test_safe_select():
    assert _is_safe("SELECT * FROM gold_stock_status WHERE status = 'low'")


def test_unsafe_drop():
    assert not _is_safe("DROP TABLE gold_stock_status")


def test_unsafe_multistatement():
    assert not _is_safe("SELECT 1; DELETE FROM x")


def test_run_gold_sql_blocks_unknown_table():
    out = run_gold_sql.invoke({"sql": "SELECT * FROM secrets"})
    assert "error" in out[0]


def test_run_gold_sql_returns_rows():
    out = run_gold_sql.invoke({"sql": "SELECT * FROM gold_stock_status"})
    assert isinstance(out, list)
    assert any(r.get("status") == "low" for r in out)
