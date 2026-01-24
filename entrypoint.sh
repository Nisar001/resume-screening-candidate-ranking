#!/bin/bash

set -e

echo "Running database migrations..."
alembic upgrade head

echo "Creating default notification preferences for demo user..."
python -c "
import asyncio
from app.core.db import AsyncSessionLocal
from app.services.notification_service import NotificationService

async def init_demo_prefs():
    async with AsyncSessionLocal() as db:
        svc = NotificationService()
        try:
            await svc.update_preferences(
                user_id='demo-user',
                email='demo@example.com',
                enable_email=True,
                enable_in_app=True,
                enable_webhook=False,
                db=db
            )
            print('Demo user preferences created')
        except Exception as e:
            print(f'Error: {e}')

asyncio.run(init_demo_prefs())
"

echo "Starting Gunicorn..."
gunicorn app.main:app \
    --workers 4 \
    --worker-class uvicorn.workers.UvicornWorker \
    --bind 0.0.0.0:8000 \
    --access-logfile - \
    --error-logfile - \
    --log-level info
