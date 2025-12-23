"""
Transaction routes
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from models.transaction import TransactionStatus
from security.jwt import get_current_user
from services.wallet_service import WalletService
from services.payment_service import PaymentService
from schemas.transaction import TransactionCreate, TransferCreate, TransactionResponse, TransactionListResponse
from services.audit_service import AuditService
from models.audit import AuditAction
from models.transaction import TransactionType
from utils.idempotency import validate_idempotency_key
from models.transaction import Transaction

router = APIRouter(prefix="/api/transactions", tags=["transactions"])


@router.post("/deposit", response_model=TransactionResponse)
async def deposit(
    wallet_id: str,
    transaction: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Deposit funds to wallet"""
    
    validate_idempotency_key(transaction.idempotency_key)
    
    wallet = WalletService.get_wallet(db, wallet_id)
    if not wallet or wallet.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )
    
    try:
        result = PaymentService.deposit(
            db,
            wallet_id,
            transaction.amount,
            transaction.idempotency_key,
            transaction.description
        )
        
        # Log action
        AuditService.log_action(
            db=db,
            user_id=current_user.id,
            action=AuditAction.TRANSACTION,
            entity_type="transaction",
            entity_id=result.id,
            new_values={
                "type": "deposit",
                "amount": transaction.amount,
                "status": result.status.value
            }
        )
        
        return result
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/withdraw", response_model=TransactionResponse)
async def withdraw(
    wallet_id: str,
    transaction: TransactionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Withdraw funds from wallet"""
    
    validate_idempotency_key(transaction.idempotency_key)
    
    wallet = WalletService.get_wallet(db, wallet_id)
    if not wallet or wallet.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )
    
    try:
        result = PaymentService.withdraw(
            db,
            wallet_id,
            transaction.amount,
            transaction.idempotency_key,
            transaction.description
        )
        
        # Log action
        AuditService.log_action(
            db=db,
            user_id=current_user.id,
            action=AuditAction.TRANSACTION,
            entity_type="transaction",
            entity_id=result.id,
            new_values={
                "type": "withdrawal",
                "amount": transaction.amount,
                "status": result.status.value
            }
        )
        
        return result
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.post("/transfer", response_model=TransactionResponse)
async def transfer(
    from_wallet_id: str,
    transfer: TransferCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Transfer funds between wallets"""
    
    validate_idempotency_key(transfer.idempotency_key)
    
    from_wallet = WalletService.get_wallet(db, from_wallet_id)
    if not from_wallet or from_wallet.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="From wallet not found"
        )
    
    to_wallet = WalletService.get_wallet(db, transfer.recipient_wallet_id)
    if not to_wallet:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="To wallet not found"
        )
    
    try:
        result = PaymentService.transfer(
            db,
            from_wallet_id,
            transfer.recipient_wallet_id,
            transfer.amount,
            transfer.idempotency_key,
            transfer.description
        )
        
        # Log action
        AuditService.log_action(
            db=db,
            user_id=current_user.id,
            action=AuditAction.TRANSFER,
            entity_type="transaction",
            entity_id=result.id,
            new_values={
                "type": "transfer",
                "from_wallet": from_wallet_id,
                "to_wallet": transfer.recipient_wallet_id,
                "amount": transfer.amount,
                "status": result.status.value
            }
        )
        
        return result
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )


@router.get("/{wallet_id}/history", response_model=TransactionListResponse)
async def get_transaction_history(
    wallet_id: str,
    limit: int = Query(50, ge=1, le=1000),
    offset: int = Query(0, ge=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get transaction history for a wallet"""
    
    wallet = WalletService.get_wallet(db, wallet_id)
    if not wallet or wallet.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Wallet not found"
        )
    
    transactions = db.query(Transaction).filter(
        Transaction.wallet_id == wallet_id
    ).order_by(Transaction.created_at.desc()).offset(offset).limit(limit).all()
    
    total = db.query(Transaction).filter(Transaction.wallet_id == wallet_id).count()
    
    return {
        "total": total,
        "transactions": transactions
    }


@router.get("/{transaction_id}", response_model=TransactionResponse)
async def get_transaction(
    transaction_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get transaction details"""
    
    transaction = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Transaction not found"
        )
    
    # Verify user owns the wallet
    wallet = WalletService.get_wallet(db, transaction.wallet_id)
    if not wallet or wallet.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized to view this transaction"
        )
    
    return transaction
