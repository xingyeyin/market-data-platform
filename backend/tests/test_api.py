import os

os.environ["MARKET_DB_URL"] = "sqlite:///./test_market.db"
os.environ["MARKET_SCHEDULER"] = "off"

from fastapi.testclient import TestClient

from app.database import Base, engine
from app.main import app


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health():
    with TestClient(app) as client:
        resp = client.get("/api/health")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"


def test_items_flow():
    with TestClient(app) as client:
        assert client.post("/api/items", json={"source_id": 999, "name": "x", "code": "y"}).status_code == 404
        resp = client.get("/api/sources")
        assert resp.status_code == 200
        assert isinstance(resp.json(), list)
