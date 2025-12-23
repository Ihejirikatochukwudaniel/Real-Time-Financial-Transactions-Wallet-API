"""
Idempotency utilities to prevent duplicate payments
"""
from typing import Optional
from sqlalchemy.orm import Session
from models.transaction import Transaction
import hashlib


class IdempotencyError(Exception):
    """Raised when idempotency check fails"""
    pass


def generate_idempotency_key(user_id: str, wallet_id: str, amount: float, recipient_id: Optional[str] = None) -> str:
    """Generate an idempotency key from transaction details"""
    key_data = f"{user_id}:{wallet_id}:{amount}:{recipient_id or ''}"
    return hashlib.sha256(key_data.encode()).hexdigest()


def check_idempotency(db: Session, idempotency_key: str) -> Optional[Transaction]:
    """
    Check if transaction with given idempotency key already exists
    Returns existing transaction if found, None otherwise
    """
    return db.query(Transaction).filter(
        Transaction.idempotency_key == idempotency_key
    ).first()


def validate_idempotency_key(key: str):
    """Validate idempotency key format"""
    if not key or len(key) < 1:
        raise ValueError("Idempotency key cannot be empty")
    if len(key) > 255:
        raise ValueError("Idempotency key too long (max 255 characters)")
