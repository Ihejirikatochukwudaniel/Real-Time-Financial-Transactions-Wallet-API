"""
Pydantic schemas for Wallet management
"""
from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional
from models.wallet import Currency


class WalletCreate(BaseModel):
    currency: Currency = Currency.USD


class WalletUpdate(BaseModel):
    is_active: Optional[bool] = None


class WalletResponse(BaseModel):
    id: str
    user_id: str
    currency: Currency
    balance: float
    reserved_balance: float
    available_balance: float
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class WalletDetailResponse(WalletResponse):
    pass


class WalletListResponse(BaseModel):
    total: int
    wallets: list[WalletResponse]


class BalanceResponse(BaseModel):
    wallet_id: str
    balance: float
    reserved_balance: float
    available_balance: float
    currency: Currency
    updated_at: datetime
