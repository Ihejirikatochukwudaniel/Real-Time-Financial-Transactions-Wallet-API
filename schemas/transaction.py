"""
Pydantic schemas for Transaction management
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from models.transaction import TransactionType, TransactionStatus


class TransactionCreate(BaseModel):
    amount: float = Field(..., gt=0)
    description: Optional[str] = None
    idempotency_key: str = Field(..., min_length=1)


class TransferCreate(BaseModel):
    recipient_wallet_id: str
    amount: float = Field(..., gt=0)
    description: Optional[str] = None
    idempotency_key: str = Field(..., min_length=1)


class TransactionResponse(BaseModel):
    id: str
    wallet_id: str
    transaction_type: TransactionType
    status: TransactionStatus
    amount: float
    description: Optional[str]
    reference_id: Optional[str]
    created_at: datetime
    updated_at: datetime
    completed_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class TransactionDetailResponse(TransactionResponse):
    idempotency_key: Optional[str]
    recipient_wallet_id: Optional[str]


class TransactionListResponse(BaseModel):
    total: int
    transactions: list[TransactionResponse]


class TransactionFilterParams(BaseModel):
    transaction_type: Optional[TransactionType] = None
    status: Optional[TransactionStatus] = None
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    min_amount: Optional[float] = None
    max_amount: Optional[float] = None
    limit: int = Field(50, ge=1, le=1000)
    offset: int = Field(0, ge=0)
