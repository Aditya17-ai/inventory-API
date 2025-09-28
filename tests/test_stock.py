import os
import pathlib
import sqlite3
import tempfile
from typing import Generator

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db


@pytest.fixture(scope="session")
def test_db_path() -> pathlib.Path:
    # Use a real file to avoid in-memory SQLite connection/threading pitfalls
    tmpdir = tempfile.gettempdir()
    db_file = pathlib.Path(tmpdir) / "inventory_test.db"
    # Ensure clean state
    if db_file.exists():
        try:
            db_file.unlink()
        except Exception:
            pass
    return db_file


@pytest.fixture(scope="session")
def test_engine(test_db_path: pathlib.Path):
    engine = create_engine(
        f"sqlite:///{test_db_path}", connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    try:
        yield engine
    finally:
        # Dispose before deleting on Windows
        engine.dispose()
        if test_db_path.exists():
            try:
                test_db_path.unlink()
            except Exception:
                pass


@pytest.fixture()
def db_session(test_engine) -> Generator:
    TestingSessionLocal = sessionmaker(bind=test_engine, autoflush=False, autocommit=False)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()


@pytest.fixture()
def client(db_session) -> Generator[TestClient, None, None]:
    # Override FastAPI dependency to use the test session
    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def create_product(client: TestClient, name: str = "Widget", description: str | None = None,
                   stock: int = 0, threshold: int = 0) -> dict:
    resp = client.post(
        "/products",
        json={
            "name": name,
            "description": description,
            "stock_quantity": stock,
            "low_stock_threshold": threshold,
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()


def test_increase_stock_and_low_stock_boundary(client: TestClient):
    # Start below threshold, then increase to meet threshold
    product = create_product(client, stock=2, threshold=5)

    # Initially should appear in low stock list (2 < 5)
    resp = client.get("/products/low_stock")
    assert resp.status_code == 200
    low = resp.json()
    assert any(p["id"] == product["id"] for p in low)

    # Increase by 3 -> stock becomes 5; boundary condition (5 !< 5)
    inc = client.post(f"/products/{product['id']}/increase_stock", json={"amount": 3})
    assert inc.status_code == 200
    assert inc.json()["stock_quantity"] == 5

    # After increase, it should no longer be in low-stock list
    resp = client.get("/products/low_stock")
    assert resp.status_code == 200
    low = resp.json()
    assert all(p["id"] != product["id"] for p in low)


def test_decrease_stock_insufficient(client: TestClient):
    product = create_product(client, stock=2, threshold=1)

    # Try to remove more than available -> 400
    dec = client.post(f"/products/{product['id']}/decrease_stock", json={"amount": 5})
    assert dec.status_code == 400
    assert "Insufficient stock" in dec.text


def test_decrease_stock_to_zero_and_low_stock(client: TestClient):
    product = create_product(client, stock=2, threshold=1)

    # Decrease to exactly zero
    dec = client.post(f"/products/{product['id']}/decrease_stock", json={"amount": 2})
    assert dec.status_code == 200
    body = dec.json()
    assert body["stock_quantity"] == 0

    # Now zero < 1 -> appears in low-stock list
    resp = client.get("/products/low_stock")
    assert resp.status_code == 200
    low = resp.json()
    assert any(p["id"] == product["id"] for p in low)
