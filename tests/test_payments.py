"""
Tests for payment endpoints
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
def setup_two_users_with_wallets(client):
    """Setup two users with wallets"""
    # Register user 1
    client.post(
        "/api/auth/register",
        json={
            "email": "user1@example.com",
            "username": "user1",
            "password": "testpass123"
        }
    )
    
    # Register user 2
    client.post(
        "/api/auth/register",
        json={
            "email": "user2@example.com",
            "username": "user2",
            "password": "testpass123"
        }
    )
    
    # Login user 1
    login1 = client.post(
        "/api/auth/login",
        json={"email": "user1@example.com", "password": "testpass123"}
    )
    token1 = login1.json()["access_token"]
    
    # Login user 2
    login2 = client.post(
        "/api/auth/login",
        json={"email": "user2@example.com", "password": "testpass123"}
    )
    token2 = login2.json()["access_token"]
    
    # Create wallet for user 1
    wallet1 = client.post(
        "/api/wallets",
        json={"currency": "USD"},
        headers={"Authorization": f"Bearer {token1}"}
    )
    wallet1_id = wallet1.json()["id"]
    
    # Create wallet for user 2
    wallet2 = client.post(
        "/api/wallets",
        json={"currency": "USD"},
        headers={"Authorization": f"Bearer {token2}"}
    )
    wallet2_id = wallet2.json()["id"]
    
    return token1, wallet1_id, token2, wallet2_id


def test_transfer_between_wallets(client, setup_two_users_with_wallets):
    """Test transfer between wallets"""
    token1, wallet1_id, token2, wallet2_id = setup_two_users_with_wallets
    
    # Deposit to user 1's wallet
    client.post(
        f"/api/transactions/deposit?wallet_id={wallet1_id}",
        json={
            "amount": 100.0,
            "description": "Initial deposit",
            "idempotency_key": str(uuid.uuid4())
        },
        headers={"Authorization": f"Bearer {token1}"}
    )
    
    # Transfer from user 1 to user 2
    response = client.post(
        f"/api/transactions/transfer?from_wallet_id={wallet1_id}",
        json={
            "recipient_wallet_id": wallet2_id,
            "amount": 50.0,
            "description": "Transfer",
            "idempotency_key": str(uuid.uuid4())
        },
        headers={"Authorization": f"Bearer {token1}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["amount"] == 50.0
    assert data["transaction_type"] == "transfer"
    assert data["status"] == "completed"
    
    # Check balances
    balance1 = client.get(
        f"/api/wallets/{wallet1_id}/balance",
        headers={"Authorization": f"Bearer {token1}"}
    )
    assert balance1.json()["balance"] == 50.0
    
    balance2 = client.get(
        f"/api/wallets/{wallet2_id}/balance",
        headers={"Authorization": f"Bearer {token2}"}
    )
    assert balance2.json()["balance"] == 50.0
