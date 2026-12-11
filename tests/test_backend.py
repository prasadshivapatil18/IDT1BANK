import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.database import Base, get_db
from backend.main import app

SQLALCHEMY_DATABASE_URL = "sqlite:///./test_banking.db"

engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    try:
        db = TestingSessionLocal()
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield

client = TestClient(app)

def test_register_and_login():
    # Register
    reg_payload = {
        "full_name": "Test User",
        "email": "testuser@example.com",
        "phone": "9998887770",
        "password": "secretpassword"
    }
    response = client.post("/auth/register", json=reg_payload)
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "testuser@example.com"
    assert data["balance"] == 0.0

    # Login
    login_payload = {
        "email": "testuser@example.com",
        "password": "secretpassword"
    }
    response = client.post("/auth/login", json=login_payload)
    assert response.status_code == 200
    token_data = response.json()
    assert "access_token" in token_data

def test_banking_flow():
    # Create User 1
    u1 = client.post("/auth/register", json={
        "full_name": "User One",
        "email": "user1@example.com",
        "phone": "1111111111",
        "password": "password123"
    }).json()

    # Create User 2
    u2 = client.post("/auth/register", json={
        "full_name": "User Two",
        "email": "user2@example.com",
        "phone": "2222222222",
        "password": "password123"
    }).json()

    # Login User 1
    token1 = client.post("/auth/login", json={
        "email": "user1@example.com",
        "password": "password123"
    }).json()["access_token"]

    headers1 = {"Authorization": f"Bearer {token1}"}

    # Deposit
    dep_res = client.post("/transactions/deposit", json={"amount": 500.0}, headers=headers1)
    assert dep_res.status_code == 200
    assert dep_res.json()["amount"] == 500.0

    # Check Balance (0 + 500 = 500)
    bal_res = client.get("/account/balance", headers=headers1)
    assert bal_res.json()["balance"] == 500.0

    # Send Money to User 2
    send_res = client.post("/transactions/send", json={
        "receiver_identifier": "user2@example.com",
        "amount": 300.0,
        "note": "For snacks"
    }, headers=headers1)
    assert send_res.status_code == 200

    # Check Balance after sending (500 - 300 = 200)
    bal_res_after = client.get("/account/balance", headers=headers1)
    assert bal_res_after.json()["balance"] == 200.0

    # Withdraw
    with_res = client.post("/transactions/withdraw", json={"amount": 200.0}, headers=headers1)
    assert with_res.status_code == 200

    # Check Balance after withdrawing (200 - 200 = 0.0)
    bal_res_final = client.get("/account/balance", headers=headers1)
    assert bal_res_final.json()["balance"] == 0.0

    # Insufficient balance test
    fail_res = client.post("/transactions/withdraw", json={"amount": 5000.0}, headers=headers1)
    assert fail_res.status_code == 400

    # Transactions history
    txs_res = client.get("/transactions", headers=headers1)
    assert len(txs_res.json()) == 3
