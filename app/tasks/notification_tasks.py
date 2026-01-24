from app.tasks.celery import celery_app
from app.core.logging import get_logger
from app.core.db import AsyncSessionLocal
from app.services.notification_service import NotificationService
from app.models.notifications import NotificationDelivery, NotificationChannelEnum
import asyncio

logger = get_logger(__name__)
notification_service = NotificationService()


@celery_app.task(bind=True, max_retries=3)
def send_notification_deliveries(self, notification_id: str):
    try:
        async def _send():
            async with AsyncSessionLocal() as db:
                from app.models.notifications import Notification
                from sqlalchemy import select
                result = await db.execute(
                    select(Notification).where(Notification.id == notification_id)
                )
                notification = result.scalar_one_or_none()
                if not notification:
                    logger.error("Notification %s not found", notification_id)
                    return

                deliveries_result = await db.execute(
                    select(NotificationDelivery).where(
                        NotificationDelivery.notification_id == notification_id,
                        NotificationDelivery.status == "pending",
                    )
                )
                deliveries = deliveries_result.scalars().all()

                for delivery in deliveries:
                    try:
                        if delivery.channel == NotificationChannelEnum.EMAIL:
                            await notification_service.send_email(delivery, notification, db)
                        elif delivery.channel == NotificationChannelEnum.IN_APP:
                            delivery.status = "sent"
                            await db.commit()
                        elif delivery.channel == NotificationChannelEnum.WEBHOOK:
                            await _send_webhook(delivery, notification)
                            delivery.status = "sent"
                            await db.commit()
                    except Exception as exc:  # noqa: BLE001
                        logger.error("Failed to send delivery %s: %s", delivery.id, exc)
                        delivery.status = "failed"
                        delivery.last_error = str(exc)
                        delivery.attempts += 1
                        await db.commit()

        asyncio.run(_send())
    except Exception as exc:  # noqa: BLE001
        logger.error("Task failed: %s. Retrying...", exc)
        raise self.retry(exc=exc, countdown=60)


async def _send_webhook(delivery: NotificationDelivery, notification) -> bool:
    import httpx
    try:
        payload = {
            "notification_id": str(notification.id),
            "type": notification.notification_type.value,
            "title": notification.title,
            "message": notification.message,
        }
        async with httpx.AsyncClient(timeout=10) as client:
            resp = await client.post(delivery.recipient, json=payload)
            return resp.status_code in [200, 201, 202]
    except Exception as exc:  # noqa: BLE001
        logger.error("Webhook delivery failed: %s", exc)
        return False
