"""
Database models for Transaction management
"""
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Enum, Text, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class TransactionType(str, enum.Enum):
    DEPOSIT = "deposit"
    WITHDRAWAL = "withdrawal"
    TRANSFER = "transfer"
    PAYMENT = "payment"
    REFUND = "refund"


class TransactionStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Transaction(Base):
    __tablename__ = "transactions"
    
    id = Column(String(36), primary_key=True)
    wallet_id = Column(String(36), ForeignKey("wallets.id"), nullable=False, index=True)
    transaction_type = Column(Enum(TransactionType), nullable=False)
    status = Column(Enum(TransactionStatus), default=TransactionStatus.PENDING)
    amount = Column(Float, nullable=False)
    description = Column(Text)
    idempotency_key = Column(String(255), unique=True, index=True)
    reference_id = Column(String(255), index=True)  # External reference
    created_at = Column(DateTime, server_default=func.now(), index=True)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    completed_at = Column(DateTime)
    
    # For transfers
    recipient_wallet_id = Column(String(36), ForeignKey("wallets.id"))
    
    # Relationships
    wallet = relationship("Wallet", back_populates="transactions", foreign_keys=[wallet_id])
    
    def __repr__(self):
        return f"<Transaction(id={self.id}, type={self.transaction_type}, status={self.status}, amount={self.amount})>"
