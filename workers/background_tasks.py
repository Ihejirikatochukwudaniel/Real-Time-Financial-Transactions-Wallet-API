"""
Background worker tasks for async processing
"""
import asyncio
from sqlalchemy.orm import Session
from database import SessionLocal
from services.webhook_service import WebhookService
import logging

logger = logging.getLogger(__name__)


async def process_webhook_deliveries():
    """Background task to process webhook deliveries"""
    db = SessionLocal()
    try:
        while True:
            failed_deliveries = WebhookService.get_failed_deliveries(db)
            
            for delivery in failed_deliveries:
                try:
                    await WebhookService.send_webhook(db, delivery.id)
                except Exception as e:
                    logger.error(f"Error sending webhook {delivery.id}: {e}")
            
            # Wait before next check
            await asyncio.sleep(60)  # Check every minute
    
    except Exception as e:
        logger.error(f"Error in webhook delivery worker: {e}")
    finally:
        db.close()


async def reconciliation_check():
    """Background task for wallet reconciliation"""
    db = SessionLocal()
    try:
        while True:
            # Implement reconciliation logic
            # This would check for inconsistencies and log them
            await asyncio.sleep(3600)  # Check every hour
    
    except Exception as e:
        logger.error(f"Error in reconciliation worker: {e}")
    finally:
        db.close()


def start_background_workers():
    """Start all background workers"""
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    
    # Create tasks
    loop.create_task(process_webhook_deliveries())
    loop.create_task(reconciliation_check())
