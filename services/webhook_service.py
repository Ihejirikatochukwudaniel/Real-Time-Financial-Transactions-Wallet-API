"""
Webhook service for webhook management and delivery
"""
import uuid
import json
import hmac
import hashlib
from sqlalchemy.orm import Session
from models.webhook import Webhook, WebhookDelivery, WebhookEvent, WebhookStatus
from datetime import datetime
from typing import Optional
import httpx
from config import get_settings

settings = get_settings()


class WebhookService:
    """Service for webhook operations"""
    
    @staticmethod
    def create_webhook(db: Session, user_id: str, url: str, events: list[WebhookEvent], secret: Optional[str] = None) -> Webhook:
        """Create a new webhook"""
        webhook = Webhook(
            id=str(uuid.uuid4()),
            user_id=user_id,
            url=url,
            events=",".join([e.value for e in events]),
            secret=secret or str(uuid.uuid4()),
            is_active=True
        )
        db.add(webhook)
        db.commit()
        db.refresh(webhook)
        return webhook
    
    @staticmethod
    def get_webhook(db: Session, webhook_id: str) -> Webhook:
        """Get webhook by ID"""
        return db.query(Webhook).filter(Webhook.id == webhook_id).first()
    
    @staticmethod
    def get_user_webhooks(db: Session, user_id: str) -> list[Webhook]:
        """Get all webhooks for a user"""
        return db.query(Webhook).filter(Webhook.user_id == user_id).all()
    
    @staticmethod
    def update_webhook(db: Session, webhook_id: str, url: Optional[str] = None, 
                      events: Optional[list[WebhookEvent]] = None, 
                      is_active: Optional[bool] = None) -> Webhook:
        """Update a webhook"""
        webhook = WebhookService.get_webhook(db, webhook_id)
        if not webhook:
            return None
        
        if url:
            webhook.url = url
        if events:
            webhook.events = ",".join([e.value for e in events])
        if is_active is not None:
            webhook.is_active = is_active
        
        webhook.updated_at = datetime.utcnow()
        db.commit()
        db.refresh(webhook)
        return webhook
    
    @staticmethod
    def delete_webhook(db: Session, webhook_id: str) -> bool:
        """Delete a webhook"""
        webhook = WebhookService.get_webhook(db, webhook_id)
        if webhook:
            db.delete(webhook)
            db.commit()
            return True
        return False
    
    @staticmethod
    def _generate_signature(payload: str, secret: str) -> str:
        """Generate HMAC signature for webhook"""
        return hmac.new(
            secret.encode(),
            payload.encode(),
            hashlib.sha256
        ).hexdigest()
    
    @staticmethod
    def queue_delivery(db: Session, webhook_id: str, event: WebhookEvent, payload: dict) -> WebhookDelivery:
        """Queue a webhook delivery"""
        delivery = WebhookDelivery(
            id=str(uuid.uuid4()),
            webhook_id=webhook_id,
            event=event,
            payload=json.dumps(payload),
            status=WebhookStatus.PENDING,
            attempt_count=0
        )
        db.add(delivery)
        db.commit()
        db.refresh(delivery)
        return delivery
    
    @staticmethod
    async def send_webhook(db: Session, delivery_id: str) -> bool:
        """Send a queued webhook delivery"""
        delivery = db.query(WebhookDelivery).filter(WebhookDelivery.id == delivery_id).first()
        if not delivery:
            return False
        
        webhook = WebhookService.get_webhook(db, delivery.webhook_id)
        if not webhook or not webhook.is_active:
            return False
        
        try:
            payload = json.loads(delivery.payload)
            signature = WebhookService._generate_signature(
                json.dumps(payload),
                webhook.secret
            )
            
            headers = {
                "X-Webhook-Signature": signature,
                "X-Webhook-Event": delivery.event.value,
                "Content-Type": "application/json"
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    webhook.url,
                    json=payload,
                    headers=headers,
                    timeout=10.0
                )
                
                if response.status_code in [200, 201, 202]:
                    delivery.status = WebhookStatus.SENT
                    delivery.sent_at = datetime.utcnow()
                    db.commit()
                    return True
                else:
                    delivery.attempt_count += 1
                    delivery.last_error = f"HTTP {response.status_code}"
                    db.commit()
                    return False
        
        except Exception as e:
            delivery.attempt_count += 1
            delivery.last_error = str(e)
            if delivery.attempt_count >= 5:
                delivery.status = WebhookStatus.FAILED
            db.commit()
            return False
    
    @staticmethod
    def get_failed_deliveries(db: Session, limit: int = 100) -> list[WebhookDelivery]:
        """Get failed webhook deliveries for retry"""
        return db.query(WebhookDelivery).filter(
            WebhookDelivery.status.in_([WebhookStatus.PENDING, WebhookStatus.FAILED]),
            WebhookDelivery.attempt_count < 5
        ).order_by(WebhookDelivery.created_at.asc()).limit(limit).all()
