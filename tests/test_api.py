import os

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from api.main import create_api
from api.database.database import Base, get_db

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_makeup.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app = create_api(engine_override=engine)
app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(scope="module")
def setup_engine():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)
    engine.dispose()
    path = "./test_makeup.db"
    if os.path.exists(path):
        try:
            os.remove(path)
        except PermissionError:
            pass


@pytest.fixture(scope="module")
def client(setup_engine):
    with TestClient(app) as test_client:
        yield test_client


def test_01_register_user(client):
    response = client.post(
        "/auth/register",
        json={"email": "testartist@example.com", "password": "securepassword123"},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["message"]
    assert body["customer"]["email"] == "testartist@example.com"
    assert "id" in body["customer"]


def test_02_login_returns_token(client):
    response = client.post(
        "/auth/login",
        json={"email": "testartist@example.com", "password": "securepassword123"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["message"]
    assert "access_token" in body


def test_03_create_product_unauthorized(client):
    response = client.post(
        "/products/",
        json={
            "name": "Luxury Foundation",
            "description": "Full coverage",
            "price_cents": 4500,
        },
    )
    assert response.status_code == 401


def test_04_full_workflow(client):
    login = client.post(
        "/auth/login",
        json={"email": "testartist@example.com", "password": "securepassword123"},
    )
    token = login.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Customer cannot create products (admin-only)
    prod_res = client.post(
        "/products/",
        json={
            "name": "Silk Foundation",
            "description": "Lightweight",
            "price_cents": 5500,
        },
        headers=headers,
    )
    assert prod_res.status_code == 403

    # Create an admin directly in DB for tests
    from api.models.customer import Customer
    from api.security import get_password_hash

    db = TestingSessionLocal()
    try:
        admin = Customer(email="admin@glowup.com", hashed_password=get_password_hash("adminpassword123"), is_admin=True)
        db.add(admin)
        db.commit()
    finally:
        db.close()

    admin_login = client.post("/auth/login", json={"email": "admin@glowup.com", "password": "adminpassword123"})
    admin_token = admin_login.json()["access_token"]
    admin_headers = {"Authorization": f"Bearer {admin_token}"}

    admin_prod_res = client.post(
        "/products/",
        json={
            "name": "Silk Foundation",
            "description": "Lightweight",
            "price_cents": 5500,
        },
        headers=admin_headers,
    )
    assert admin_prod_res.status_code == 201
    product_id = admin_prod_res.json()["product"]["id"]
    order_res = client.post("/orders/", json={"product_id": product_id, "quantity": 2}, headers=headers)
    assert order_res.status_code == 201
    order_body = order_res.json()["order"]
    assert order_body["product"]["id"] == product_id
    assert order_body["product"]["name"] == "Silk Foundation"
    assert order_body["product"]["price_cents"] == 5500

    # Non-admin cannot list all customers
    list_res = client.get("/customers/", headers=headers)
    assert list_res.status_code == 403

    # Admin can list all customers
    admin_list = client.get("/customers/", headers=admin_headers)
    assert admin_list.status_code == 200
    customers = admin_list.json()
    assert isinstance(customers, list)
    emails = {c["email"] for c in customers}
    assert "testartist@example.com" in emails
    assert "admin@glowup.com" in emails
