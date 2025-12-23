"""
Webhook routes
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from database import get_db
from models.user import User
from security.jwt import get_current_user
from services.webhook_service import WebhookService
from schemas.webhook import WebhookCreate, WebhookUpdate, WebhookResponse
from typing import List

router = APIRouter(prefix="/api/webhooks", tags=["webhooks"])


@router.post("", response_model=WebhookResponse)
async def create_webhook(
    webhook_create: WebhookCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Create a new webhook"""
    
    webhook = WebhookService.create_webhook(
        db,
        current_user.id,
        str(webhook_create.url),
        webhook_create.events,
        webhook_create.secret
    )
    
    return webhook


@router.get("", response_model=List[WebhookResponse])
async def list_webhooks(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """List all webhooks for current user"""
    
    webhooks = WebhookService.get_user_webhooks(db, current_user.id)
    
    return webhooks


@router.get("/{webhook_id}", response_model=WebhookResponse)
async def get_webhook(
    webhook_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Get webhook details"""
    
    webhook = WebhookService.get_webhook(db, webhook_id)
    
    if not webhook or webhook.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    return webhook


@router.put("/{webhook_id}", response_model=WebhookResponse)
async def update_webhook(
    webhook_id: str,
    webhook_update: WebhookUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Update a webhook"""
    
    webhook = WebhookService.get_webhook(db, webhook_id)
    
    if not webhook or webhook.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    updated = WebhookService.update_webhook(
        db,
        webhook_id,
        str(webhook_update.url) if webhook_update.url else None,
        webhook_update.events,
        webhook_update.is_active
    )
    
    return updated


@router.delete("/{webhook_id}")
async def delete_webhook(
    webhook_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """Delete a webhook"""
    
    webhook = WebhookService.get_webhook(db, webhook_id)
    
    if not webhook or webhook.user_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Webhook not found"
        )
    
    WebhookService.delete_webhook(db, webhook_id)
    
    return {"message": "Webhook deleted"}
