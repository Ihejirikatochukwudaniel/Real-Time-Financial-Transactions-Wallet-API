"""
Tests for wallet endpoints
"""
import pytest
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal, Base, engine
from models.wallet import Currency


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
def auth_token(client):
    """Get an authenticated token"""
    # Register and login
    client.post(
        "/api/auth/register",
        json={
            "email": "test@example.com",
            "username": "testuser",
            "password": "testpass123"
        }
    )
    
    response = client.post(
        "/api/auth/login",
        json={
            "email": "test@example.com",
            "password": "testpass123"
        }
    )
    
    return response.json()["access_token"]


def test_create_wallet(client, auth_token):
    """Test creating a wallet"""
    response = client.post(
        "/api/wallets",
        json={"currency": "USD"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["currency"] == "USD"
    assert data["balance"] == 0.0


def test_list_wallets(client, auth_token):
    """Test listing wallets"""
    # Create two wallets
    client.post(
        "/api/wallets",
        json={"currency": "USD"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    client.post(
        "/api/wallets",
        json={"currency": "EUR"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    response = client.get(
        "/api/wallets",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 2


def test_get_wallet_balance(client, auth_token):
    """Test getting wallet balance"""
    # Create wallet
    create_response = client.post(
        "/api/wallets",
        json={"currency": "USD"},
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    wallet_id = create_response.json()["id"]
    
    response = client.get(
        f"/api/wallets/{wallet_id}/balance",
        headers={"Authorization": f"Bearer {auth_token}"}
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["balance"] == 0.0
    assert data["currency"] == "USD"
