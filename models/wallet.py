"""
Database models for Wallet management
"""
from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Enum, Boolean
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
import enum
from database import Base


class Currency(str, enum.Enum):
    USD = "USD"
    EUR = "EUR"
    GBP = "GBP"
    JPY = "JPY"
    AUD = "AUD"
    CAD = "CAD"
    CHF = "CHF"
    CNY = "CNY"


class Wallet(Base):
    __tablename__ = "wallets"
    
    id = Column(String(36), primary_key=True)
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    currency = Column(Enum(Currency), default=Currency.USD, nullable=False)
    balance = Column(Float, default=0.0, nullable=False)
    reserved_balance = Column(Float, default=0.0, nullable=False)  # For pending transactions
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    # Relationships
    user = relationship("User")
    transactions = relationship("Transaction", back_populates="wallet")
    
    @property
    def available_balance(self):
        return self.balance - self.reserved_balance
    
    def __repr__(self):
        return f"<Wallet(id={self.id}, currency={self.currency}, balance={self.balance})>"
