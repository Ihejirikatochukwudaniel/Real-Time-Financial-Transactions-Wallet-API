"""
Tests for transaction endpoints
"""
import pytest
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal, Base, engine
import uuid


@pytest.fixture(scope="function")
def db():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    """Create a test client"""
    return TestClient(app)


@pytest.fixture
def setup_user_with_wallet(client):
    """Setup a user with a wallet and return token and wallet_id"""
    # Register
    client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "testpass123"
        }
    )
    
    # Login
    login_response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "testpass123"
        }
    )
    
    token = login_response.json()["access_token"]
    
    # Create wallet
    wallet_response = client.post(
        "/api/wallets",
        json={"currency": "USD"},
        headers={"Authorization": f"Bearer {token}"}
    )
    
    wallet_id = wallet_response.json()["id"]
    
    return token, wallet_id


def test_deposit(client, setup_user_with_wallet):
    """Test deposit transaction"""
    token, wallet_id = setup_user_with_wallet
    
    response = client.post(
        f"/api/transactions/deposit?wallet_id={wallet_id}",
        json={
            "amount": 100.0,
            "description": "Test deposit",
            "idempotency_key": str(uuid.uuid4())
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 100.0
    assert data["transaction_type"] == "deposit"
    assert data["status"] == "completed"


def test_idempotent_deposit(client, setup_user_with_wallet):
    """Test idempotent deposit"""
    token, wallet_id = setup_user_with_wallet
    
    idempotency_key = str(uuid.uuid4())
    
    # First deposit
    response1 = client.post(
        f"/api/transactions/deposit?wallet_id={wallet_id}",
        json={
            "amount": 100.0,
            "description": "Test deposit",
            "idempotency_key": idempotency_key
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Second deposit with same idempotency key
    response2 = client.post(
        f"/api/transactions/deposit?wallet_id={wallet_id}",
        json={
            "amount": 100.0,
            "description": "Test deposit",
            "idempotency_key": idempotency_key
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response1.status_code == 200
    assert response2.status_code == 200
    assert response1.json()["id"] == response2.json()["id"]


def test_withdraw(client, setup_user_with_wallet):
    """Test withdrawal transaction"""
    token, wallet_id = setup_user_with_wallet
    
    # Deposit first
    client.post(
        f"/api/transactions/deposit?wallet_id={wallet_id}",
        json={
            "amount": 100.0,
            "description": "Initial deposit",
            "idempotency_key": str(uuid.uuid4())
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    # Withdraw
    response = client.post(
        f"/api/transactions/withdraw?wallet_id={wallet_id}",
        json={
            "amount": 50.0,
            "description": "Test withdrawal",
            "idempotency_key": str(uuid.uuid4())
        },
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 50.0
    assert data["transaction_type"] == "withdrawal"


def test_transaction_history(client, setup_user_with_wallet):
    """Test getting transaction history"""
    token, wallet_id = setup_user_with_wallet
    
    # Create multiple transactions
    for i in range(3):
        client.post(
            f"/api/transactions/deposit?wallet_id={wallet_id}",
            json={
                "amount": 50.0,
                "description": f"Deposit {i}",
                "idempotency_key": str(uuid.uuid4())
            },
            headers={"Authorization": f"Bearer {token}"}
        )
    
    # Get history
    response = client.get(
        f"/api/transactions/{wallet_id}/history",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 3
