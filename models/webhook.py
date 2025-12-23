"""
Database models for Webhook management
"""
from sqlalchemy import Column, String, DateTime, ForeignKey, Text, Enum, Boolean, Integer
from sqlalchemy.sql import func
import enum
from database import Base


class WebhookEvent(str, enum.Enum):
    TRANSACTION_COMPLETED = "transaction.completed"
    TRANSACTION_FAILED = "transaction.failed"
    WALLET_UPDATED = "wallet.updated"
    PAYMENT_PROCESSED = "payment.processed"


class WebhookStatus(str, enum.Enum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"


class Webhook(Base):
    __tablename__ = "webhooks"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    url = Column(String(2048), nullable=False)
    events = Column(String(500), nullable=False)  # Comma-separated events
    is_active = Column(Boolean, default=True)
    secret = Column(String(255))
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<Webhook(id={self.id}, url={self.url})>"


class WebhookDelivery(Base):
    __tablename__ = "webhook_deliveries"
    
    id = Column(String(36), primary_key=True)
    webhook_id = Column(String(36), ForeignKey("webhooks.id"), nullable=False, index=True)
    event = Column(Enum(WebhookEvent), nullable=False)
    payload = Column(Text, nullable=False)  # JSON
    status = Column(Enum(WebhookStatus), default=WebhookStatus.PENDING)
    attempt_count = Column(Integer, default=0)
    last_error = Column(Text)
    created_at = Column(DateTime, server_default=func.now())
    sent_at = Column(DateTime)
    
    def __repr__(self):
        return f"<WebhookDelivery(id={self.id}, event={self.event}, status={self.status})>"
