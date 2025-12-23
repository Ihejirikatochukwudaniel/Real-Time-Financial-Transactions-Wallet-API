"""
Wallet routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from security.jwt import get_current_user
from services.wallet_service import WalletService
from schemas.wallet import WalletCreate, WalletResponse, WalletListResponse, BalanceResponse
from services.audit_service import AuditService
from models.audit import AuditAction

router = APIRouter(prefix="/api/wallets", tags=["wallets"])


@router.post("", response_model=WalletResponse)
async def create_wallet(
    wallet_create: WalletCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new wallet"""
    
    wallet = WalletService.create_wallet(db, current_user.id, wallet_create)
    
    # Log action
    AuditService.log_action(
        db=db,
        user_id=current_user.id,
        action=AuditAction.CREATE,
        entity_type="wallet",
        entity_id=wallet.id,
        new_values={"currency": wallet.currency.value}
    )
    
    return wallet


@router.get("", response_model=WalletListResponse)
async def list_wallets(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all wallets for current user"""
    
    wallets = WalletService.get_user_wallets(db, current_user.id)
    
    return {
        "total": len(wallets),
        "wallets": wallets
    }


@router.get("/{wallet_id}", response_model=WalletResponse)
async def get_wallet(
    wallet_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get wallet details"""
    
    wallet = WalletService.get_wallet(db, wallet_id)
    
    if not wallet or wallet.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )
    
    return wallet


@router.get("/{wallet_id}/balance", response_model=BalanceResponse)
async def get_balance(
    wallet_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get wallet balance"""
    
    wallet = WalletService.get_wallet(db, wallet_id)
    
    if not wallet or wallet.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )
    
    return {
        "wallet_id": wallet.id,
        "balance": wallet.balance,
        "reserved_balance": wallet.reserved_balance,
        "available_balance": wallet.available_balance,
        "currency": wallet.currency,
        "updated_at": wallet.updated_at
    }
