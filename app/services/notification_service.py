from typing import List
from uuid import UUID
from sqlalchemy import select, delete, String
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import datetime

from app.core.logging import get_logger
from app.models.notifications import (
    Notification,
    NotificationDelivery,
    NotificationPreference,
    NotificationTypeEnum,
    NotificationChannelEnum,
)
from app.services.email_service import EmailNotifier

logger = get_logger(__name__)
email_notifier = EmailNotifier()


class NotificationService:
    async def create_notification(
        self,
        user_id: str,
        notification_type: NotificationTypeEnum,
        title: str,
        message: str,
        db: AsyncSession,
        related_job_id: UUID = None,
        related_candidate_id: UUID = None,
    ) -> Notification:
        notification = Notification(
            user_id=user_id,
            notification_type=notification_type,
            title=title,
            message=message,
            related_job_id=related_job_id,
            related_candidate_id=related_candidate_id,
        )
        db.add(notification)
        await db.commit()
        await db.refresh(notification)
        return notification

    async def schedule_deliveries(
        self, notification: Notification, user_id: str, db: AsyncSession
    ) -> List[NotificationDelivery]:
        prefs_result = await db.execute(
            select(NotificationPreference).where(NotificationPreference.user_id == user_id)
        )
        prefs = prefs_result.scalar_one_or_none()
        if not prefs:
            logger.warning("No notification preferences for user %s", user_id)
            return []

        deliveries: List[NotificationDelivery] = []
        if prefs.enable_in_app:
            in_app = NotificationDelivery(
                notification_id=notification.id,
                channel=NotificationChannelEnum.IN_APP,
                recipient=user_id,
            )
            db.add(in_app)
            deliveries.append(in_app)

        if prefs.enable_email and prefs.email:
            email_delivery = NotificationDelivery(
                notification_id=notification.id,
                channel=NotificationChannelEnum.EMAIL,
                recipient=prefs.email,
            )
            db.add(email_delivery)
            deliveries.append(email_delivery)

        if prefs.enable_webhook and prefs.webhook_url:
            webhook = NotificationDelivery(
                notification_id=notification.id,
                channel=NotificationChannelEnum.WEBHOOK,
                recipient=prefs.webhook_url,
            )
            db.add(webhook)
            deliveries.append(webhook)

        await db.commit()
        for d in deliveries:
            await db.refresh(d)
        return deliveries

    async def list_notifications(self, user_id: str, unread_only: bool = False, db: AsyncSession = None) -> List[Notification]:
        query = select(Notification).where(Notification.user_id == user_id)
        if unread_only:
            query = query.where(Notification.is_read == False)  # noqa: E712
        query = query.order_by(Notification.created_at.desc())
        result = await db.execute(query)
        return result.scalars().all()

    async def mark_as_read(self, notification_id: UUID, user_id: str, db: AsyncSession) -> Notification:
        # Normalize to UUID if possible
        if isinstance(notification_id, str):
            try:
                notification_id = UUID(notification_id)
            except Exception:
                pass

        # Try native UUID comparison first; fall back to string cast for SQLite
        result = await db.execute(
            select(Notification).where(
                Notification.id == notification_id,
                Notification.user_id == user_id,
            )
        )
        notification = result.scalar_one_or_none()
        if not notification:
            notif_id = str(notification_id)
            result = await db.execute(
                select(Notification).where(
                    Notification.id.cast(String) == notif_id,
                    Notification.user_id == user_id,
                )
            )
            notification = result.scalar_one_or_none()
        if not notification:
            raise ValueError("Notification not found")
        notification.is_read = True
        notification.read_at = datetime.utcnow()
        await db.commit()
        await db.refresh(notification)
        return notification

    async def get_preferences(self, user_id: str, db: AsyncSession) -> NotificationPreference:
        result = await db.execute(
            select(NotificationPreference).where(NotificationPreference.user_id == user_id)
        )
        return result.scalar_one_or_none()

    async def update_preferences(
        self,
        user_id: str,
        email: str = None,
        enable_email: bool = None,
        enable_in_app: bool = None,
        enable_webhook: bool = None,
        webhook_url: str = None,
        db: AsyncSession = None,
    ) -> NotificationPreference:
        prefs = await self.get_preferences(user_id, db)
        if not prefs:
            prefs = NotificationPreference(user_id=user_id, email=email or "")
            db.add(prefs)
        if email is not None:
            prefs.email = email
        if enable_email is not None:
            prefs.enable_email = enable_email
        if enable_in_app is not None:
            prefs.enable_in_app = enable_in_app
        if enable_webhook is not None:
            prefs.enable_webhook = enable_webhook
        if webhook_url is not None:
            prefs.webhook_url = webhook_url
        prefs.updated_at = datetime.utcnow()
        await db.commit()
        await db.refresh(prefs)
        return prefs

    async def send_email(self, delivery: NotificationDelivery, notification: Notification, db: AsyncSession) -> bool:
        result = await email_notifier.send(
            to_email=delivery.recipient,
            subject=notification.title,
            body=notification.message,
        )
        if result:
            delivery.status = "sent"
            delivery.sent_at = datetime.utcnow()
        else:
            delivery.status = "failed"
            delivery.attempts += 1
        await db.commit()
        return result
