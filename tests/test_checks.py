"""Tests con SQLite en memoria — no necesitas una base de datos real para correr esto."""
import pytest
from sqlalchemy import create_engine, text
from dqg.checks import check_not_null, check_unique, check_min_rows


@pytest.fixture
def conn():
    engine = create_engine("sqlite:///:memory:")
    with engine.connect() as c:
        c.execute(text("CREATE TABLE orders (id INTEGER, customer_id INTEGER, amount REAL)"))
        c.execute(text("INSERT INTO orders VALUES (1, 101, 250.0)"))
        c.execute(text("INSERT INTO orders VALUES (2, NULL, 100.0)"))
        c.commit()
        yield c

def test_not_null_detecta_nulls(conn):
    r = check_not_null(conn, "orders", "customer_id", "cliente no nulo")
    assert r.passed is False

def test_unique_pasa(conn):
    r = check_unique(conn, "orders", "id", "IDs únicos")
    assert r.passed is True

def test_min_rows_pasa(conn):
    r = check_min_rows(conn, "orders", 1, "tabla no vacía")
    assert r.passed is True
