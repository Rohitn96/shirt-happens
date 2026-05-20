"""Offline unit tests (no API key / no network needed).

Run:  pytest -q
"""
import os
import sqlite3
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import build_db  # noqa: E402
import sql_helper  # noqa: E402


def test_build_db_creates_expected_data(tmp_path, monkeypatch):
    db_file = tmp_path / "test.db"
    monkeypatch.setattr(build_db, "DB_PATH", str(db_file))
    build_db.build(seed=42, n_shirts=100)
    conn = sqlite3.connect(db_file)
    try:
        shirts = conn.execute("SELECT COUNT(*) FROM t_shirts").fetchone()[0]
        discounts = conn.execute("SELECT COUNT(*) FROM discounts").fetchone()[0]
    finally:
        conn.close()
    assert shirts == 100
    assert discounts == 10


def test_build_db_is_deterministic(tmp_path, monkeypatch):
    a = tmp_path / "a.db"
    b = tmp_path / "b.db"
    monkeypatch.setattr(build_db, "DB_PATH", str(a))
    build_db.build(seed=1, n_shirts=50)
    monkeypatch.setattr(build_db, "DB_PATH", str(b))
    build_db.build(seed=1, n_shirts=50)
    rows_a = sqlite3.connect(a).execute("SELECT * FROM t_shirts ORDER BY t_shirt_id").fetchall()
    rows_b = sqlite3.connect(b).execute("SELECT * FROM t_shirts ORDER BY t_shirt_id").fetchall()
    assert rows_a == rows_b


def test_is_safe_select_accepts_reads():
    assert sql_helper.is_safe_select("SELECT * FROM t_shirts")
    assert sql_helper.is_safe_select("  select count(*) from t_shirts where color='Red';  ")
    assert sql_helper.is_safe_select("WITH x AS (SELECT 1) SELECT * FROM x")


def test_is_safe_select_rejects_writes_and_injection():
    assert not sql_helper.is_safe_select("DROP TABLE t_shirts")
    assert not sql_helper.is_safe_select("DELETE FROM t_shirts")
    assert not sql_helper.is_safe_select("UPDATE t_shirts SET price=0")
    assert not sql_helper.is_safe_select("SELECT 1; DROP TABLE t_shirts")  # multi-statement
    assert not sql_helper.is_safe_select("")


def test_clean_sql_strips_fences_and_prefix():
    assert sql_helper.clean_sql("```sql\nSELECT 1\n```") == "SELECT 1"
    assert sql_helper.clean_sql("SQLQuery: SELECT 1") == "SELECT 1"
    assert sql_helper.clean_sql("  SELECT 1  ") == "SELECT 1"
