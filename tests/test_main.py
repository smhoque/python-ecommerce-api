
from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_home():
    response = client.get("/")

    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_get_products():
    response = client.get("/api/products")

    assert response.status_code == 200
    assert response.json()["count"] == 3


def test_get_product():
    response = client.get("/api/products/1")

    assert response.status_code == 200
    assert response.json()["name"] == "Laptop"


def test_product_not_found():
    response = client.get("/api/products/999")

    assert response.status_code == 404
