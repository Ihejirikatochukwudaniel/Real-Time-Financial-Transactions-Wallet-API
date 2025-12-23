"""
Wallet service for wallet operations
"""
import uuid
from sqlalchemy.orm import Session
from models.wallet import Wallet
from models.transaction import Transaction, TransactionStatus
from schemas.wallet import WalletCreate
from datetime import datetime


class WalletService:
    """Service for wallet operations"""
    
    @staticmethod
    def create_wallet(db: Session, user_id: str, wallet_create: WalletCreate) -> Wallet:
        """Create a new wallet for user"""
        wallet = Wallet(
            id=str(uuid.uuid4()),
            user_id=user_id,
            currency=wallet_create.currency,
            balance=0.0,
            reserved_balance=0.0
        )
        db.add(wallet)
        db.commit()
        db.refresh(wallet)
        return wallet
    
    @staticmethod
    def get_wallet(db: Session, wallet_id: str) -> Wallet:
        """Get wallet by ID"""
        return db.query(Wallet).filter(Wallet.id == wallet_id).first()
    
    @staticmethod
    def get_user_wallets(db: Session, user_id: str) -> list[Wallet]:
        """Get all wallets for a user"""
        return db.query(Wallet).filter(Wallet.user_id == user_id).all()
    
    @staticmethod
    def get_wallet_balance(db: Session, wallet_id: str) -> dict:
        """Get wallet balance information"""
        wallet = WalletService.get_wallet(db, wallet_id)
        if not wallet:
            return None
        
        return {
            "wallet_id": wallet.id,
            "balance": wallet.balance,
            "reserved_balance": wallet.reserved_balance,
            "available_balance": wallet.available_balance,
            "currency": wallet.currency.value
        }
    
    @staticmethod
    def reserve_balance(db: Session, wallet_id: str, amount: float) -> bool:
        """Reserve balance for a pending transaction"""
        wallet = WalletService.get_wallet(db, wallet_id)
        if not wallet:
            return False
        
        if wallet.available_balance < amount:
            return False
        
        wallet.reserved_balance += amount
        db.commit()
        return True
    
    @staticmethod
    def release_reserved_balance(db: Session, wallet_id: str, amount: float):
        """Release reserved balance (transaction failed/cancelled)"""
        wallet = WalletService.get_wallet(db, wallet_id)
        if wallet:
            wallet.reserved_balance = max(0, wallet.reserved_balance - amount)
            db.commit()
    
    @staticmethod
    def add_balance(db: Session, wallet_id: str, amount: float):
        """Add balance to wallet"""
        wallet = WalletService.get_wallet(db, wallet_id)
        if wallet:
            wallet.balance += amount
            wallet.reserved_balance = max(0, wallet.reserved_balance)
            wallet.updated_at = datetime.utcnow()
            db.commit()
    
    @staticmethod
    def subtract_balance(db: Session, wallet_id: str, amount: float) -> bool:
        """Subtract balance from wallet"""
        wallet = WalletService.get_wallet(db, wallet_id)
        if wallet and wallet.available_balance >= amount:
            wallet.balance -= amount
            wallet.updated_at = datetime.utcnow()
            db.commit()
            return True
        return False
