# Quick Start Guide

## Running the Application Locally

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Start the Server

```bash
python main.py
```

The API will run on `http://localhost:8000`

### 3. Access API Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Example API Usage

### 1. Register a User

```bash
curl -X POST "http://localhost:8000/api/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "username": "john",
    "password": "SecurePassword123",
    "full_name": "John Doe"
  }'
```

Response:
```json
{
  "id": "uuid",
  "email": "john@example.com",
  "username": "john",
  "full_name": "John Doe",
  "role": "user",
  "is_active": true,
  "is_verified": false,
  "created_at": "2024-01-01T00:00:00",
  "last_login": null
}
```

### 2. Login

```bash
curl -X POST "http://localhost:8000/api/auth/login" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "john@example.com",
    "password": "SecurePassword123"
  }'
```

Response:
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "refresh_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 1800
}
```

Save the `access_token` for subsequent requests.

### 3. Create a Wallet

```bash
TOKEN="your-access-token-here"

curl -X POST "http://localhost:8000/api/wallets" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "currency": "USD"
  }'
```

Response:
```json
{
  "id": "wallet-uuid",
  "user_id": "user-uuid",
  "currency": "USD",
  "balance": 0.0,
  "reserved_balance": 0.0,
  "available_balance": 0.0,
  "is_active": true,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### 4. Deposit Funds

```bash
WALLET_ID="wallet-uuid-from-step-3"
TOKEN="your-access-token-here"

curl -X POST "http://localhost:8000/api/transactions/deposit?wallet_id=$WALLET_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 500.0,
    "description": "Initial deposit",
    "idempotency_key": "deposit-001"
  }'
```

Response:
```json
{
  "id": "transaction-uuid",
  "wallet_id": "wallet-uuid",
  "transaction_type": "deposit",
  "status": "completed",
  "amount": 500.0,
  "description": "Initial deposit",
  "reference_id": null,
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00",
  "completed_at": "2024-01-01T00:00:00"
}
```

### 5. Check Balance

```bash
WALLET_ID="wallet-uuid"
TOKEN="your-access-token-here"

curl -X GET "http://localhost:8000/api/wallets/$WALLET_ID/balance" \
  -H "Authorization: Bearer $TOKEN"
```

Response:
```json
{
  "wallet_id": "wallet-uuid",
  "balance": 500.0,
  "reserved_balance": 0.0,
  "available_balance": 500.0,
  "currency": "USD",
  "updated_at": "2024-01-01T00:00:00"
}
```

### 6. Withdraw Funds

```bash
WALLET_ID="wallet-uuid"
TOKEN="your-access-token-here"

curl -X POST "http://localhost:8000/api/transactions/withdraw?wallet_id=$WALLET_ID" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "amount": 100.0,
    "description": "Withdrawal",
    "idempotency_key": "withdrawal-001"
  }'
```

### 7. View Transaction History

```bash
WALLET_ID="wallet-uuid"
TOKEN="your-access-token-here"

curl -X GET "http://localhost:8000/api/transactions/$WALLET_ID/history?limit=10&offset=0" \
  -H "Authorization: Bearer $TOKEN"
```

### 8. Create a Webhook

```bash
TOKEN="your-access-token-here"

curl -X POST "http://localhost:8000/api/webhooks" \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "url": "https://example.com/webhooks",
    "events": ["transaction.completed", "wallet.updated"],
    "secret": "my-webhook-secret"
  }'
```

## Key Concepts

### Idempotency Keys

Prevent duplicate transactions by using the same idempotency key:

```bash
# These two requests will only process once
curl -X POST "http://localhost:8000/api/transactions/deposit?wallet_id=$WALLET_ID" \
  -d '{"amount": 100, "idempotency_key": "unique-key-123"}'

curl -X POST "http://localhost:8000/api/transactions/deposit?wallet_id=$WALLET_ID" \
  -d '{"amount": 100, "idempotency_key": "unique-key-123"}'

# Returns the same transaction both times
```

### Multi-Currency Support

Create wallets in different currencies:

```bash
# Create EUR wallet
curl -X POST "http://localhost:8000/api/wallets" \
  -d '{"currency": "EUR"}'

# Create GBP wallet
curl -X POST "http://localhost:8000/api/wallets" \
  -d '{"currency": "GBP"}'

# Supported: USD, EUR, GBP, JPY, AUD, CAD, CHF, CNY
```

### Real-Time Balance Tracking

Balances are updated immediately:

- **balance**: Total funds in wallet
- **reserved_balance**: Funds reserved for pending transactions
- **available_balance**: Funds available for use (balance - reserved_balance)

## Troubleshooting

### Database Issues

```bash
# Reset database
python -c "from database import Base, engine; Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)"
```

### Token Issues

```bash
# If token expires, use refresh token
curl -X POST "http://localhost:8000/api/auth/refresh" \
  -H "Content-Type: application/json" \
  -d '{"refresh_token": "your-refresh-token"}'
```

### Run Tests

```bash
pytest
pytest -v  # Verbose
pytest --cov=.  # With coverage
```

## Next Steps

1. Read the full [README.md](README.md) for detailed documentation
2. Explore the API with Swagger at `/docs`
3. Run the test suite to verify setup
4. Customize configuration in `config.py`
5. Deploy to your preferred hosting platform

## Useful Commands

```bash
# Install dependencies
pip install -r requirements.txt

# Run application
python main.py

# Run tests
pytest

# Format code
black .

# Check syntax
python -m py_compile *.py

# View database
sqlite3 wallet_api.db

# Check logs
grep -r "ERROR" .
```

Enjoy building with the Wallet API! 🚀
