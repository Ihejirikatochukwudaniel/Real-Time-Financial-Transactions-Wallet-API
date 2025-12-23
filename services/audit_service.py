"""
Audit service for logging user actions
"""
import uuid
import json
from sqlalchemy.orm import Session
from models.audit import AuditLog, AuditAction
from datetime import datetime
from typing import Optional, Any


class AuditService:
    """Service for audit logging"""
    
    @staticmethod
    def log_action(
        db: Session,
        user_id: Optional[str],
        action: AuditAction,
        entity_type: str,
        entity_id: Optional[str] = None,
        old_values: Optional[dict] = None,
        new_values: Optional[dict] = None,
        ip_address: Optional[str] = None,
        user_agent: Optional[str] = None,
        status: str = "success",
        details: Optional[str] = None
    ) -> AuditLog:
        """Log an action to audit trail"""
        
        audit_log = AuditLog(
            id=str(uuid.uuid4()),
            user_id=user_id,
            action=action,
            entity_type=entity_type,
            entity_id=entity_id,
            old_values=json.dumps(old_values) if old_values else None,
            new_values=json.dumps(new_values) if new_values else None,
            ip_address=ip_address,
            user_agent=user_agent,
            status=status,
            details=details,
            created_at=datetime.utcnow()
        )
        
        db.add(audit_log)
        db.commit()
        
        return audit_log
    
    @staticmethod
    def get_user_audit_logs(db: Session, user_id: str, limit: int = 100, offset: int = 0) -> list[AuditLog]:
        """Get audit logs for a user"""
        return db.query(AuditLog).filter(
            AuditLog.user_id == user_id
        ).order_by(AuditLog.created_at.desc()).offset(offset).limit(limit).all()
    
    @staticmethod
    def get_entity_audit_logs(db: Session, entity_type: str, entity_id: str) -> list[AuditLog]:
        """Get audit logs for a specific entity"""
        return db.query(AuditLog).filter(
            AuditLog.entity_type == entity_type,
            AuditLog.entity_id == entity_id
        ).order_by(AuditLog.created_at.desc()).all()
    
    @staticmethod
    def get_action_logs(db: Session, action: AuditAction, limit: int = 100) -> list[AuditLog]:
        """Get logs for a specific action"""
        return db.query(AuditLog).filter(
            AuditLog.action == action
        ).order_by(AuditLog.created_at.desc()).limit(limit).all()
    
    @staticmethod
    def log_transaction(
        db: Session,
        user_id: str,
        transaction_id: str,
        transaction_type: str,
        amount: float,
        status: str,
        ip_address: Optional[str] = None
    ):
        """Log a transaction"""
        return AuditService.log_action(
            db=db,
            user_id=user_id,
            action=AuditAction.TRANSACTION,
            entity_type="transaction",
            entity_id=transaction_id,
            new_values={
                "type": transaction_type,
                "amount": amount,
                "status": status
            },
            ip_address=ip_address,
            status=status
        )
