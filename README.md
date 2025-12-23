# Real-Time Financial Transactions & Wallet API

A production-ready FastAPI application for managing multi-currency wallets, transactions, and payments with enterprise-grade security, reliability, and performance.

## Features

✅ **Multi-Currency Support** - USD, EUR, GBP, JPY, AUD, CAD, CHF, CNY with real-time exchange rates

✅ **Wallet Management** - Create and manage multiple wallets per user

✅ **Transaction History** - Complete audit trail of all transactions with timestamps

✅ **Idempotent Payments** - Prevent duplicate transactions using idempotency keys

✅ **JWT Authentication** - Secure token-based authentication with access and refresh tokens

✅ **Role-Based Access Control (RBAC)** - Admin, User, and Merchant roles with granular permissions

✅ **Real-Time Balance Updates** - Immediate balance synchronization across all operations

✅ **Webhook Integrations** - Send events to external systems with signature verification

✅ **Audit Logging** - Complete audit trail for compliance and security

✅ **Background Workers** - Async webhook delivery and reconciliation tasks

✅ **Error Handling** - Comprehensive error handling and validation

## Project Structure

```
Real-Time Financial Transactions & Wallet API/
├── models/               # Database models
│   ├── user.py          # User and role definitions
│   ├── wallet.py        # Wallet model
│   ├── transaction.py   # Transaction model
│   ├── webhook.py       # Webhook models
│   └── audit.py         # Audit log model
├── schemas/             # Pydantic validation schemas
│   ├── user.py
│   ├── wallet.py
│   ├── transaction.py
│   └── webhook.py
├── routes/              # API endpoints
│   ├── auth.py          # Authentication endpoints
│   ├── wallets.py       # Wallet endpoints
│   ├── transactions.py  # Transaction endpoints
│   └── webhooks.py      # Webhook endpoints
├── services/            # Business logic
│   ├── wallet_service.py      # Wallet operations
│   ├── payment_service.py     # Payment processing
│   ├── webhook_service.py     # Webhook management
│   └── audit_service.py       # Audit logging
├── security/            # Security utilities
│   ├── jwt.py           # JWT token handling
│   └── rbac.py          # Role-based access control
├── utils/               # Utility functions
│   ├── idempotency.py   # Idempotency handling
│   └── currency.py      # Currency conversion
├── workers/             # Background tasks
│   └── background_tasks.py
├── tests/               # Test suite
│   ├── test_auth.py
│   ├── test_wallets.py
│   ├── test_transactions.py
│   └── test_payments.py
├── main.py              # FastAPI application
├── config.py            # Configuration settings
├── database.py          # Database setup
├── requirements.txt     # Dependencies
└── .env                 # Environment variables
```

## Installation

### Prerequisites

- Python 3.10+
- pip or conda

### Setup

1. Clone the repository
```bash
cd "Real-Time Financial Transactions & Wallet API"
```

2. Create a virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies
```bash
pip install -r requirements.txt
```

4. Configure environment variables
```bash
# Edit .env file with your settings
# Default values are provided, change SECRET_KEY for production
```

5. Initialize the database
```bash
python -c "from database import init_db; init_db()"
```

6. Run the application
```bash
python main.py
```

The API will be available at `http://localhost:8000`

## API Documentation

### Interactive API Docs
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Authentication Endpoints

#### Register User
```http
POST /api/auth/register
Content-Type: application/json

{
  "email": "user@example.com",
  "username": "username",
  "password": "securepassword123",
  "full_name": "John Doe"
}
```

#### Login
```http
POST /api/auth/login
Content-Type: application/json

{
  "email": "user@example.com",
  "password": "securepassword123"
}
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

### Wallet Endpoints

#### Create Wallet
```http
POST /api/wallets
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "currency": "USD"
}
```

#### List Wallets
```http
GET /api/wallets
Authorization: Bearer {access_token}
```

#### Get Wallet Balance
```http
GET /api/wallets/{wallet_id}/balance
Authorization: Bearer {access_token}
```

### Transaction Endpoints

#### Deposit
```http
POST /api/transactions/deposit?wallet_id={wallet_id}
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "amount": 100.0,
  "description": "Account funding",
  "idempotency_key": "unique-deposit-key-123"
}
```

#### Withdraw
```http
POST /api/transactions/withdraw?wallet_id={wallet_id}
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "amount": 50.0,
  "description": "Withdrawal",
  "idempotency_key": "unique-withdrawal-key-456"
}
```

#### Transfer
```http
POST /api/transactions/transfer?from_wallet_id={wallet_id}
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "recipient_wallet_id": "recipient-wallet-id",
  "amount": 75.0,
  "description": "Transfer to friend",
  "idempotency_key": "unique-transfer-key-789"
}
```

#### Transaction History
```http
GET /api/transactions/{wallet_id}/history?limit=50&offset=0
Authorization: Bearer {access_token}
```

### Webhook Endpoints

#### Create Webhook
```http
POST /api/webhooks
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "url": "https://example.com/webhooks",
  "events": ["transaction.completed", "wallet.updated"],
  "secret": "webhook-secret-key"
}
```

#### List Webhooks
```http
GET /api/webhooks
Authorization: Bearer {access_token}
```

#### Update Webhook
```http
PUT /api/webhooks/{webhook_id}
Authorization: Bearer {access_token}
Content-Type: application/json

{
  "url": "https://example.com/webhooks/updated",
  "is_active": true
}
```

## Key Features in Detail

### 1. Idempotent Payments

All payment endpoints require an `idempotency_key` to prevent duplicate transactions:

```python
# Same key = guaranteed same result
{
  "amount": 100.0,
  "idempotency_key": "deposit-user-1-2024-01-01"
}
```

### 2. Multi-Currency Wallet

Create wallets in different currencies with automatic conversion:

```python
# User can have multiple wallets in different currencies
wallets = [
  {"currency": "USD", "balance": 1000},
  {"currency": "EUR", "balance": 850},
  {"currency": "GBP", "balance": 700}
]
```

### 3. Real-Time Balance Updates

Balances are updated immediately with reserve tracking for pending transactions:

```json
{
  "balance": 1000.0,
  "reserved_balance": 250.0,
  "available_balance": 750.0
}
```

### 4. JWT Authentication

Secure token-based authentication with role-based access control:

```python
# Token includes user info and role
{
  "user_id": "uuid",
  "email": "user@example.com",
  "role": "user",  # admin, user, merchant
  "exp": 1234567890
}
```

### 5. Audit Logging

Complete audit trail for compliance:

```json
{
  "user_id": "uuid",
  "action": "transaction",
  "entity_type": "transaction",
  "entity_id": "transaction-uuid",
  "old_values": null,
  "new_values": {"amount": 100, "status": "completed"},
  "created_at": "2024-01-01T00:00:00"
}
```

### 6. Webhook Integrations

Send signed webhooks to external systems:

```json
{
  "event": "transaction.completed",
  "timestamp": "2024-01-01T00:00:00Z",
  "data": {
    "transaction_id": "uuid",
    "amount": 100.0,
    "status": "completed"
  }
}
```

Header: `X-Webhook-Signature: sha256-hash`

## Running Tests

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_auth.py -v

# Run with coverage
pytest --cov=. --cov-report=html
```

## Database

The application uses SQLite by default but supports any SQLAlchemy-compatible database.

### Switching Database

Update `DATABASE_URL` in `.env`:

```bash
# PostgreSQL
DATABASE_URL=postgresql://user:password@localhost/wallet_db

# MySQL
DATABASE_URL=mysql://user:password@localhost/wallet_db
```

## Security Considerations

1. **Change SECRET_KEY**: Update the `SECRET_KEY` in `.env` for production
2. **Use HTTPS**: Always use HTTPS in production
3. **Rate Limiting**: Consider adding rate limiting middleware
4. **Input Validation**: All inputs are validated using Pydantic
5. **Password Hashing**: Passwords are hashed using bcrypt
6. **Token Expiration**: Access tokens expire after configured duration
7. **CORS**: Configured to accept requests from all origins (modify in production)

## Performance Optimization

- SQLite is used for development; use PostgreSQL for production
- Indexes on frequently queried fields (user_id, wallet_id, created_at)
- Transaction status caching for real-time updates
- Async background workers for webhook delivery
- Connection pooling for database operations

## Monitoring and Logging

- All actions logged to audit trail
- Background workers for failed webhook retries
- Health check endpoint at `/health`
- Structured logging with timestamps

## Error Handling

All errors return appropriate HTTP status codes with descriptive messages:

- `400` - Bad Request (validation error)
- `401` - Unauthorized (authentication required)
- `403` - Forbidden (insufficient permissions)
- `404` - Not Found
- `500` - Internal Server Error

## Production Deployment

1. Use PostgreSQL instead of SQLite
2. Set `SECRET_KEY` to a strong random value
3. Configure CORS for your domain
4. Use HTTPS and set secure cookie flags
5. Run behind a reverse proxy (nginx, Cloudflare)
6. Set up proper logging and monitoring
7. Use environment-specific configuration
8. Set up database backups and replication
9. Configure rate limiting
10. Use API keys for external integrations

## Contributing

1. Create a feature branch
2. Write tests for new features
3. Ensure all tests pass
4. Submit a pull request

## License

MIT License - See LICENSE file for details

## Support

For issues, questions, or contributions, please open an issue on the repository.

---

**Built with FastAPI, SQLAlchemy, and modern Python best practices by Tochukwu.**
