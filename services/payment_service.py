"""
Payment service for payment processing
"""
import uuid
from sqlalchemy.orm import Session
from models.transaction import Transaction, TransactionType, TransactionStatus
from models.wallet import Wallet
from services.wallet_service import WalletService
from utils.idempotency import check_idempotency
from datetime import datetime


class PaymentService:
    """Service for payment processing"""
    
    @staticmethod
    def deposit(db: Session, wallet_id: str, amount: float, idempotency_key: str, description: str = None) -> Transaction:
        """Process a deposit"""
        # Check idempotency
        existing = check_idempotency(db, idempotency_key)
        if existing:
            return existing
        
        wallet = WalletService.get_wallet(db, wallet_id)
        if not wallet:
            raise ValueError("Wallet not found")
        
        # Create transaction
        transaction = Transaction(
            id=str(uuid.uuid4()),
            wallet_id=wallet_id,
            transaction_type=TransactionType.DEPOSIT,
            status=TransactionStatus.PROCESSING,
            amount=amount,
            description=description,
            idempotency_key=idempotency_key
        )
        
        db.add(transaction)
        db.commit()
        
        # Add balance
        WalletService.add_balance(db, wallet_id, amount)
        
        # Mark as completed
        transaction.status = TransactionStatus.COMPLETED
        transaction.completed_at = datetime.utcnow()
        db.commit()
        db.refresh(transaction)
        
        return transaction
    
    @staticmethod
    def withdraw(db: Session, wallet_id: str, amount: float, idempotency_key: str, description: str = None) -> Transaction:
        """Process a withdrawal"""
        # Check idempotency
        existing = check_idempotency(db, idempotency_key)
        if existing:
            return existing
        
        wallet = WalletService.get_wallet(db, wallet_id)
        if not wallet:
            raise ValueError("Wallet not found")
        
        if wallet.available_balance < amount:
            raise ValueError("Insufficient balance")
        
        # Create transaction
        transaction = Transaction(
            id=str(uuid.uuid4()),
            wallet_id=wallet_id,
            transaction_type=TransactionType.WITHDRAWAL,
            status=TransactionStatus.PROCESSING,
            amount=amount,
            description=description,
            idempotency_key=idempotency_key
        )
        
        db.add(transaction)
        db.commit()
        
        # Subtract balance
        success = WalletService.subtract_balance(db, wallet_id, amount)
        
        if success:
            transaction.status = TransactionStatus.COMPLETED
            transaction.completed_at = datetime.utcnow()
        else:
            transaction.status = TransactionStatus.FAILED
        
        db.commit()
        db.refresh(transaction)
        
        return transaction
    
    @staticmethod
    def transfer(db: Session, from_wallet_id: str, to_wallet_id: str, amount: float, 
                idempotency_key: str, description: str = None) -> Transaction:
        """Process a transfer between wallets"""
        # Check idempotency
        existing = check_idempotency(db, idempotency_key)
        if existing:
            return existing
        
        from_wallet = WalletService.get_wallet(db, from_wallet_id)
        to_wallet = WalletService.get_wallet(db, to_wallet_id)
        
        if not from_wallet or not to_wallet:
            raise ValueError("Wallet not found")
        
        if from_wallet.available_balance < amount:
            raise ValueError("Insufficient balance")
        
        # Reserve balance
        if not WalletService.reserve_balance(db, from_wallet_id, amount):
            raise ValueError("Cannot reserve balance")
        
        # Create transaction
        transaction = Transaction(
            id=str(uuid.uuid4()),
            wallet_id=from_wallet_id,
            recipient_wallet_id=to_wallet_id,
            transaction_type=TransactionType.TRANSFER,
            status=TransactionStatus.PROCESSING,
            amount=amount,
            description=description,
            idempotency_key=idempotency_key
        )
        
        db.add(transaction)
        db.commit()
        
        try:
            # Process transfer
            WalletService.subtract_balance(db, from_wallet_id, amount)
            WalletService.add_balance(db, to_wallet_id, amount)
            WalletService.release_reserved_balance(db, from_wallet_id, amount)
            
            transaction.status = TransactionStatus.COMPLETED
            transaction.completed_at = datetime.utcnow()
        except Exception as e:
            WalletService.release_reserved_balance(db, from_wallet_id, amount)
            transaction.status = TransactionStatus.FAILED
        
        db.commit()
        db.refresh(transaction)
        
        return transaction
    
    @staticmethod
    def process_payment(db: Session, wallet_id: str, amount: float, 
                       idempotency_key: str, description: str = None) -> Transaction:
        """Process a payment (generic)"""
        # Check idempotency
        existing = check_idempotency(db, idempotency_key)
        if existing:
            return existing
        
        wallet = WalletService.get_wallet(db, wallet_id)
        if not wallet:
            raise ValueError("Wallet not found")
        
        if wallet.available_balance < amount:
            raise ValueError("Insufficient balance")
        
        transaction = Transaction(
            id=str(uuid.uuid4()),
            wallet_id=wallet_id,
            transaction_type=TransactionType.PAYMENT,
            status=TransactionStatus.PROCESSING,
            amount=amount,
            description=description,
            idempotency_key=idempotency_key
        )
        
        db.add(transaction)
        db.commit()
        
        success = WalletService.subtract_balance(db, wallet_id, amount)
        
        if success:
            transaction.status = TransactionStatus.COMPLETED
            transaction.completed_at = datetime.utcnow()
        else:
            transaction.status = TransactionStatus.FAILED
        
        db.commit()
        db.refresh(transaction)
        
        return transaction
