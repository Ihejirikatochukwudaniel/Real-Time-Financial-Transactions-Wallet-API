"""
Pydantic schemas for Webhook management
"""
from pydantic import BaseModel, HttpUrl, Field
from datetime import datetime
from typing import Optional, List
from models.webhook import WebhookEvent, WebhookStatus


class WebhookCreate(BaseModel):
    url: HttpUrl
    events: List[WebhookEvent]
    secret: Optional[str] = None


class WebhookUpdate(BaseModel):
    url: Optional[HttpUrl] = None
    events: Optional[List[WebhookEvent]] = None
    is_active: Optional[bool] = None


class WebhookResponse(BaseModel):
    id: str
    user_id: str
    url: str
    events: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class WebhookDeliveryResponse(BaseModel):
    id: str
    webhook_id: str
    event: WebhookEvent
    status: WebhookStatus
    attempt_count: int
    created_at: datetime
    sent_at: Optional[datetime]
    
    class Config:
        from_attributes = True


class WebhookEventPayload(BaseModel):
    event: WebhookEvent
    timestamp: datetime
    data: dict
